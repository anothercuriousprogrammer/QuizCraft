
from datetime import datetime, timezone
from bson import ObjectId

from repositories.session_repository import SessionRepository
from repositories.quiz_repository import QuizRepository
from repositories.quiz_attempt_repository import QuizAttemptRepository
from services.leaderboard_service import LeaderboardService


class InvalidQuizAttemptDataError(Exception):
    """Raised when submitted quiz-attempt data is invalid."""
    pass


class UserSessionNotFoundError(Exception):
    """Raised when the submitted user session does not exist."""
    pass


class QuizNotFoundError(Exception):
    """Raised when the requested published quiz does not exist."""
    pass


class QuizAttemptService:
    """
    Handles the application logic related to quiz attempts.

    Validates submitted answers, calculates scores, saves completed
    attempts and triggers leaderboard updates.
    """

    def __init__(
        self,
        quiz_repository: QuizRepository,
        session_repository: SessionRepository,
        quiz_attempt_repository: QuizAttemptRepository,
        leaderboard_service: LeaderboardService
    ):
        """
        Initializes the service with the required repositories and service.

        Args:
            quiz_repository: Retrieves published quizzes.
            session_repository: Retrieves user sessions.
            quiz_attempt_repository: Saves completed quiz attempts.
            leaderboard_service: Handles leaderboard updates.
        """
        self.quiz_repository = quiz_repository
        self.session_repository = session_repository
        self.quiz_attempt_repository = quiz_attempt_repository
        self.leaderboard_service = leaderboard_service

    def submit_attempt(self, quiz_id, data):
        """
        Validates and evaluates a completed quiz attempt.

        Args:
            quiz_id: The quiz ID received through the URL.
            data: The JSON data received from Angular.

        Returns:
            A dictionary containing the attempt ID and score.
        """

        # Check whether the request contains a valid JSON object.
        if not isinstance(data, dict):
            raise InvalidQuizAttemptDataError("Invalid JSON data.")

        # Retrieve the player session ID and submitted answers.
        user_session_id = data.get("user_session_id")
        answers = data.get("answers")

        # Validate the quiz ID received through the URL.
        if not ObjectId.is_valid(quiz_id):
            raise InvalidQuizAttemptDataError("Invalid quiz ID.")

        # Convert the quiz ID string into a MongoDB ObjectId.
        quiz_object_id = ObjectId(quiz_id)

        # Validate the player session ID.
        if (
            not isinstance(user_session_id, str)
            or not ObjectId.is_valid(user_session_id)
        ):
            raise InvalidQuizAttemptDataError(
                "Invalid user session ID."
            )

        # Convert the session ID string into a MongoDB ObjectId.
        session_object_id = ObjectId(user_session_id)

        # Check that the submitted answers are provided as a list.
        if not isinstance(answers, list):
            raise InvalidQuizAttemptDataError(
                "Answers must be provided as a list."
            )

        # Retrieve the player session from MongoDB.
        user_session = self.session_repository.find_by_id(
            session_object_id
        )

        # Return an error if the session does not exist.
        if user_session is None:
            raise UserSessionNotFoundError(
                "User session not found."
            )

        # Retrieve the quiz only if it has been published.
        quiz = self.quiz_repository.find_published_by_id(
            quiz_object_id
        )

        # Return an error if no published quiz exists with this ID.
        if quiz is None:
            raise QuizNotFoundError("Quiz not found.")

        # Make sure exactly one answer was submitted for every question.
        if len(answers) != len(quiz["questions"]):
            raise InvalidQuizAttemptDataError(
                "An answer must be submitted for every question."
            )

        # Check that every submitted answer is a non-empty string.
        for answer in answers:
            if not isinstance(answer, str) or not answer.strip():
                raise InvalidQuizAttemptDataError(
                    "All questions must have a selected answer."
                )

        # Remove unnecessary spaces from the submitted answers.
        answers = [answer.strip() for answer in answers]

        # Calculate the score using the correct answers stored in MongoDB.
        score = 0

        # Compare each submitted answer with the corresponding correct answer.
        for index, question in enumerate(quiz["questions"]):
            if answers[index] == question["correct_answer"]:
                score += 1

        # Record the current date and time of the completed attempt.
        completed_at = datetime.now(timezone.utc)

        # Create a document containing the completed quiz attempt.
        attempt = {
            "quiz_id": quiz_object_id,
            "quiz_title": quiz["title"],
            "user_session_id": session_object_id,
            "username": user_session["username"],
            "answers": answers,
            "score": score,
            "total_questions": len(quiz["questions"]),
            "completed_at": completed_at
        }

        # Save the completed attempt in MongoDB.
        result = self.quiz_attempt_repository.create_attempt(attempt)

        # Update the leaderboard using the completed attempt.
        self.leaderboard_service.update_leaderboard(
            quiz,
            user_session,
            score,
            completed_at
        )

        # Return the result expected by Angular.
        return {
            "message": "Quiz submitted successfully.",
            "attempt_id": str(result.inserted_id),
            "score": score,
            "total_questions": len(quiz["questions"])
        }
