
from datetime import datetime, timezone
import random

from bson import ObjectId

from repositories.session_repository import SessionRepository
from repositories.quiz_repository import QuizRepository


# Custom exceptions allow the routes to distinguish
# between invalid input and resources that do not exist.
class InvalidQuizDataError(Exception):
    """Raised when the supplied quiz data is invalid."""
    pass


class UserSessionNotFoundError(Exception):
    """Raised when the referenced user session does not exist."""
    pass


class QuizNotFoundError(Exception):
    """Raised when the requested quiz does not exist."""
    pass


class QuizService:
    """
    Handles the business logic related to quizzes.

    Uses repositories to access quiz and user session data.
    """

    def __init__(self, quiz_repository: QuizRepository, session_repository: SessionRepository):
        """
        Initializes the service with the required repositories.

        Args:
            quiz_repository: Handles database operations for quizzes.
            session_repository: Handles database operations for user sessions.
        """
        self.quiz_repository = quiz_repository
        self.session_repository = session_repository

    def create_quiz(self, data):
        """
        Validates the quiz information and creates a new draft quiz.

        Args:
            data: Dictionary containing title, description and user_session_id.

        Returns:
            Dictionary containing the new quiz ID and its status.
        """

        # Make sure the request contains a JSON object.
        if not isinstance(data, dict):
            raise InvalidQuizDataError("Request body must be a JSON object.")

        title = data.get("title")
        description = data.get("description")
        user_session_id = data.get("user_session_id")

        # Validate the quiz title.
        if not isinstance(title, str) or not title.strip():
            raise InvalidQuizDataError("Quiz title is required.")

        # Validate the description.
        if not isinstance(description, str):
            raise InvalidQuizDataError("Quiz description must be a string.")

        # Validate the user session ID.
        if not isinstance(user_session_id, str) or not ObjectId.is_valid(user_session_id):
            raise InvalidQuizDataError("Invalid user session ID.")

        # Convert the string ID into a MongoDB ObjectId.
        session_object_id = ObjectId(user_session_id)

        # Check whether the user session actually exists.
        session = self.session_repository.find_by_id(session_object_id)

        if session is None:
            raise UserSessionNotFoundError("User session not found.")

        # Build the quiz document that will be stored in MongoDB.
        quiz_document = {
            "title": title.strip(),
            "description": description.strip(),
            "author": session["username"],
            "user_session_id": session_object_id,
            "created_at": datetime.now(timezone.utc),
            "status": "draft"
        }

        # Save the quiz through the repository.
        result = self.quiz_repository.create_quiz(quiz_document)

        # Return the information needed by the API.
        return {
            "quiz_id": str(result.inserted_id),
            "status": "draft"
        }

    def save_questions(self, quiz_id, data):
        """
        Validates and saves the questions for a quiz.

        Publishing the questions changes the quiz status to published.

        Args:
            quiz_id: String representation of the quiz ObjectId.
            data: Dictionary containing the questions.

        Returns:
            Dictionary containing the quiz ID and question count.
        """

        # Validate the quiz ID before converting it.
        if not ObjectId.is_valid(quiz_id):
            raise InvalidQuizDataError("Invalid quiz ID.")

        quiz_object_id = ObjectId(quiz_id)

        # Validate the request body.
        if not isinstance(data, dict):
            raise InvalidQuizDataError("Request body must be a JSON object.")

        questions = data.get("questions")

        if not isinstance(questions, list) or not questions:
            raise InvalidQuizDataError("At least one question is required.")

        cleaned_questions = []

        # Validate each question and prepare it for storage.
        for question in questions:

            if not isinstance(question, dict):
                raise InvalidQuizDataError("Each question must be an object.")

            question_text = question.get("question_text")
            correct_answer = question.get("correct_answer")
            incorrect_answers = question.get("incorrect_answers")

            if not isinstance(question_text, str) or not question_text.strip():
                raise InvalidQuizDataError("Question text is required.")

            if not isinstance(correct_answer, str) or not correct_answer.strip():
                raise InvalidQuizDataError("Correct answer is required.")

            if not isinstance(incorrect_answers, list):
                raise InvalidQuizDataError("Incorrect answers must be a list.")

            # Every incorrect answer must be a string.
            if not all(isinstance(answer, str) for answer in incorrect_answers):
                raise InvalidQuizDataError("All incorrect answers must be strings.")

            # Remove surrounding whitespace and ignore empty answers.
            cleaned_incorrect_answers = [
                answer.strip()
                for answer in incorrect_answers
                if answer.strip()
            ]

            if len(cleaned_incorrect_answers) == 0:
                raise InvalidQuizDataError(
                    "Each question must have at least one incorrect answer."
                )

            cleaned_questions.append({
                "question_text": question_text.strip(),
                "correct_answer": correct_answer.strip(),
                "incorrect_answers": cleaned_incorrect_answers
            })

        # Save the questions and publish the quiz.
        result = self.quiz_repository.update_questions(
            quiz_object_id,
            cleaned_questions
        )

        # A matched_count of zero means that the quiz ID was valid,
        # but no quiz with that ID exists.
        if result.matched_count == 0:
            raise QuizNotFoundError("Quiz not found.")

        return {
            "quiz_id": quiz_id,
            "question_count": len(cleaned_questions)
        }

    def get_recent_quizzes(self):
        """
        Retrieves the five most recently published quizzes.

        Returns:
            Dictionary containing a list of quiz summaries.
        """

        # Find the 5 most recently created quizzes.
        # The repository handles the database query and sorting.
        quizzes = self.quiz_repository.find_recent_published(limit=5)

        # Convert MongoDB documents into API-friendly dictionaries.
        quiz_list = []

        for quiz in quizzes:
            quiz_list.append({
                "quiz_id": str(quiz["_id"]),
                "title": quiz["title"],
                "author": quiz["author"],
                "created_at": quiz["created_at"].isoformat()
            })

        return {"quizzes": quiz_list}

    def get_quiz(self, quiz_id):
        """
        Retrieves a published quiz and prepares its answer options.

        Correct answers are not returned separately to the frontend.
        All answer options are shuffled before being returned.

        Args:
            quiz_id: String representation of the quiz ObjectId.

        Returns:
            Dictionary containing the quiz information and questions.
        """

        # Validate the quiz ID.
        if not ObjectId.is_valid(quiz_id):
            raise InvalidQuizDataError("Invalid quiz ID.")

        quiz_object_id = ObjectId(quiz_id)

        # Retrieve only published quizzes.
        quiz = self.quiz_repository.find_published_by_id(quiz_object_id)

        if quiz is None:
            raise QuizNotFoundError("Quiz not found.")

        questions = []

        # Prepare the questions for the frontend.
        for question in quiz["questions"]:

            # Combine correct and incorrect answers.
            options = [
                question["correct_answer"],
                *question["incorrect_answers"]
            ]

            # Randomize the order of the options.
            random.shuffle(options)

            # Do not include the correct answer in the response.
            questions.append({
                "question_text": question["question_text"],
                "options": options
            })

        return {
            "quiz_id": str(quiz["_id"]),
            "title": quiz["title"],
            "description": quiz["description"],
            "author": quiz["author"],
            "questions": questions
        }
