from datetime import datetime, timezone
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
from bson.errors import InvalidId
import random


"""
QuizCraft backend application.

Provides the Flask application, MongoDB connection,
and API endpoints used by the Angular frontend.
"""

# Create the Flask application.
app = Flask(__name__)

# Allow our Angular frontend to communicate with Flask.
CORS(app, origins=["http://localhost:4200"])

# Connect to the local MongoDB server.
client = MongoClient("mongodb://localhost:27017/")

# Select the database.
# MongoDB creates it automatically when we first insert data.
db = client["quizcraft"]

# The collection used to store user sessions.
user_sessions = db["user_sessions"]

# The collection used to store quizzes.
quizzes = db["quizzes"]

# The collection used to store completed quiz attempts.
quiz_attempts = db["quiz_attempts"]

# The collection used to store the best result for each quiz.
quiz_leaderboards = db["quiz_leaderboards"]


@app.route("/api/user-sessions", methods=["POST"])
def create_user_session():
    """
    Creates a new user session.

    Receives a username from the Angular frontend, validates it,
    stores the username and creation timestamp in MongoDB,
    and returns the generated session ID and username.

    Returns:
        201: Session successfully created.
        400: Request body is missing, invalid, or contains an invalid username.
    """

    # Read the JSON data sent by Angular.
    data = request.get_json(silent=True)

    # Check whether the request contains valid JSON.
    if not data:
        return jsonify({"error": "A JSON request body is required."}), 400

    # Retrieve the username from the request.
    username = data.get("username")

    # Check whether the username is a non-empty string.
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "A valid username is required."}), 400

    # Remove unnecessary spaces from the beginning and end.
    username = username.strip()

    # Create the session document to be stored in MongoDB.
    session_document = {
        "username": username,
        "created_at": datetime.now(timezone.utc)
    }

    # Insert the session document into the collection.
    result = user_sessions.insert_one(session_document)

    # Return the generated session ID and username to Angular.
    return jsonify({
        "session_id": str(result.inserted_id),
        "username": username
    }), 201

@app.route("/api/quizzes", methods=["POST"])
def create_quiz():
    """
    Creates a new quiz.

    Receives the quiz title, description and creator's session ID
    from Angular. Validates the information and stores a new quiz
    document in MongoDB.

    Returns:
        201: Quiz successfully created.
        400: Request data is missing or invalid.
        404: The specified user session does not exist.
    """

    # Read the JSON data sent by Angular.
    data = request.get_json(silent=True)

    # Check whether the request contains a valid JSON object.
    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON request body is required."}), 400

    # Retrieve the quiz information from the request.
    title = data.get("title")
    description = data.get("description")
    user_session_id = data.get("user_session_id")

    # Validate the quiz title.
    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "A valid quiz title is required."}), 400

    # Validate the description.
    if not isinstance(description, str):
        return jsonify({"error": "A valid quiz description is required."}), 400

    # Validate the user session ID.
    if not isinstance(user_session_id, str) or not ObjectId.is_valid(user_session_id):
        return jsonify({"error": "A valid user session ID is required."}), 400

    # Remove unnecessary whitespace.
    title = title.strip()
    description = description.strip()

    # Convert the session ID from a string into a MongoDB ObjectId.
    session_object_id = ObjectId(user_session_id)

    # Check whether the specified user session exists.
    user_session = user_sessions.find_one({"_id": session_object_id})

    if user_session is None:
        return jsonify({"error": "The specified user session does not exist."}), 404

    # Create the quiz document that will be stored in MongoDB.
    quiz_document = {
        "title": title,
        "description": description,
        "author": user_session["username"],
        "user_session_id": session_object_id,
        "created_at": datetime.now(timezone.utc),
        "status": "draft"
    }

    # Insert the new quiz into the quizzes collection.
    result = quizzes.insert_one(quiz_document)

    # Return the generated quiz ID and its initial status to Angular.
    return jsonify({
        "quiz_id": str(result.inserted_id),
        "status": "draft"
    }), 201

@app.route("/api/quizzes/<quiz_id>/questions", methods=["POST"])
def save_quiz_questions(quiz_id):
    """
    Saves all questions belonging to an existing quiz.

    Receives the quiz ID through the URL and the questions
    through the JSON request body.

    Validates and cleans the questions before saving them
    inside the corresponding quiz document in MongoDB.

    Returns:
        200: Questions successfully saved.
        400: Invalid quiz ID or invalid request data.
        404: Quiz does not exist.
    """

    # Convert the quiz ID from the URL into a MongoDB ObjectId.
    try:
        quiz_object_id = ObjectId(quiz_id)
    except InvalidId:
        return jsonify({"error": "Invalid quiz ID."}), 400

    # Read the JSON data sent by Angular.
    data = request.get_json(silent=True)

    # Make sure the request contains a JSON object.
    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON request body is required."}), 400

    # Retrieve the questions array from the request.
    questions = data.get("questions")

    # Make sure the questions field contains a non-empty list.
    if not isinstance(questions, list) or len(questions) == 0:
        return jsonify({"error": "At least one question is required."}), 400

    # This list will contain the validated and cleaned questions.
    cleaned_questions = []

    # Validate every question individually.
    for index, question in enumerate(questions):

        # Make sure each question is a JSON object.
        if not isinstance(question, dict):
            return jsonify({
                "error": f"Question {index + 1} must be a JSON object."
            }), 400

        # Retrieve the question text and correct answer.
        question_text = question.get("question_text")
        correct_answer = question.get("correct_answer")

        # Make sure both values are non-empty strings.
        if not isinstance(question_text, str) or not question_text.strip():
            return jsonify({
                "error": f"Question {index + 1} must have question text."
            }), 400

        if not isinstance(correct_answer, str) or not correct_answer.strip():
            return jsonify({
                "error": f"Question {index + 1} must have a correct answer."
            }), 400

        # Retrieve the incorrect answers.
        incorrect_answers = question.get("incorrect_answers")

        # Make sure incorrect answers are provided as a list.
        if not isinstance(incorrect_answers, list):
            return jsonify({
                "error": f"Question {index + 1} must have an incorrect answers list."
            }), 400

        # Validate and clean each incorrect answer.
        cleaned_incorrect_answers = []

        for answer in incorrect_answers:

            # Every incorrect answer must be a string.
            if not isinstance(answer, str):
                return jsonify({
                    "error": f"Incorrect answers in question {index + 1} must be strings."
                }), 400

            # Remove unnecessary whitespace.
            answer = answer.strip()

            # Keep only non-empty answers.
            if answer:
                cleaned_incorrect_answers.append(answer)

        # Require at least one non-empty incorrect answer.
        if not cleaned_incorrect_answers:
            return jsonify({
                "error": f"Question {index + 1} must have at least one incorrect answer."
            }), 400

        # Add the validated question to our cleaned list.
        cleaned_questions.append({
            "question_text": question_text.strip(),
            "correct_answer": correct_answer.strip(),
            "incorrect_answers": cleaned_incorrect_answers
        })

    # Save the questions and publish the quiz in the same update.
    result = quizzes.update_one(
        {"_id": quiz_object_id},
        {
            "$set": {
                "questions": cleaned_questions,
                "status": "published"
            }
        }
    )

    # Check whether a quiz with the provided ID exists.
    if result.matched_count == 0:
        return jsonify({"error": "Quiz not found."}), 404

    # Return confirmation to Angular.
    return jsonify({
        "quiz_id": quiz_id,
        "question_count": len(cleaned_questions)
    }), 200

@app.route("/api/quizzes/recent", methods=["GET"])
def get_recent_quizzes():
    """
    Retrieves the five most recently published quizzes.

    Sorts published quizzes by their creation date, with the newest
    quizzes first, and returns the information needed by the frontend.

    Returns:
        200: A list of the five most recently published quizzes.
    """

    # Retrieve the five most recently published quizzes.
    recent_quizzes = quizzes.find(
        {"status": "published"}
    ).sort(
        "created_at", -1
    ).limit(5)

    # Prepare a list containing only the information
    # that the frontend needs to display.
    quiz_list = []

    for quiz in recent_quizzes:

        # Add the relevant quiz information to the response list.
        quiz_list.append({
            "quiz_id": str(quiz["_id"]),
            "title": quiz["title"],
            "author": quiz["author"],
            "created_at": quiz["created_at"].isoformat()
        })

    # Return the list of quizzes as JSON.
    return jsonify({
        "quizzes": quiz_list
    }), 200

@app.route("/api/quizzes/<quiz_id>", methods=["GET"])
def get_quiz(quiz_id):
    """
    Retrieves a published quiz for a user who wants to solve it.

    Receives the quiz ID through the URL, retrieves the corresponding
    published quiz from MongoDB, and prepares its questions for the frontend.

    The correct answers are combined with the incorrect answers and
    shuffled. Only the question text and shuffled answer options are
    returned to Angular, so the correct answers are not exposed.

    Returns:
        200: Quiz successfully retrieved.
        400: The supplied quiz ID has an invalid format.
        404: No published quiz exists with the supplied ID.
    """

    # Check whether the supplied quiz ID has a valid format.
    if not ObjectId.is_valid(quiz_id):
        return jsonify({
            "error": "Invalid quiz ID."
        }), 400

    # Convert the string into a MongoDB ObjectId.
    quiz_object_id = ObjectId(quiz_id)

    # Retrieve the quiz only if it has been published.
    quiz = quizzes.find_one({
        "_id": quiz_object_id,
        "status": "published"
    })

    # Return an error if no published quiz exists with this ID.
    if quiz is None:
        return jsonify({
            "error": "Quiz not found."
        }), 404

    # Prepare the questions without exposing their correct answers.
    questions_for_player = []

    for question in quiz["questions"]:

        # Combine the correct and incorrect answers into one options list.
        answer_options = [
            question["correct_answer"],
            *question["incorrect_answers"]
        ]

        # Randomize the order of the answer options.
        random.shuffle(answer_options)

        # Only send the question text and possible answers to Angular.
        questions_for_player.append({
            "question_text": question["question_text"],
            "options": answer_options
        })

    # Prepare the quiz information returned to the frontend.
    quiz_data = {
        "quiz_id": str(quiz["_id"]),
        "title": quiz["title"],
        "description": quiz["description"],
        "author": quiz["author"],
        "questions": questions_for_player
    }

    # Return the quiz information as JSON.
    return jsonify(quiz_data), 200

@app.route("/api/quizzes/<quiz_id>/attempts", methods=["POST"])
def submit_quiz_attempt(quiz_id):
    """
    Submits and evaluates a completed quiz attempt.

    Receives the player's session ID and selected answers from Angular.
    Retrieves the corresponding published quiz and user session,
    calculates the score, saves the attempt, and updates the leaderboard
    if the new result is better.

    Returns:
        201: Quiz attempt successfully submitted and evaluated.
        400: Invalid quiz ID, session ID, request data, or answers.
        404: User session or published quiz not found.
    """

    # Read the JSON data sent by Angular.
    data = request.get_json(silent=True)

    # Check whether the request contains a valid JSON object.
    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON data."
        }), 400

    # Retrieve the player session ID and submitted answers.
    user_session_id = data.get("user_session_id")
    answers = data.get("answers")

    # Validate the quiz ID received through the URL.
    if not ObjectId.is_valid(quiz_id):
        return jsonify({
            "error": "Invalid quiz ID."
        }), 400

    # Convert the quiz ID string into a MongoDB ObjectId.
    quiz_object_id = ObjectId(quiz_id)

    # Validate the player session ID.
    if (
        not isinstance(user_session_id, str)
        or not ObjectId.is_valid(user_session_id)
    ):
        return jsonify({
            "error": "Invalid user session ID."
        }), 400

    # Convert the session ID string into a MongoDB ObjectId.
    session_object_id = ObjectId(user_session_id)

    # Check that the submitted answers are provided as a JSON array.
    if not isinstance(answers, list):
        return jsonify({
            "error": "Answers must be provided as a list."
        }), 400

    # Retrieve the player session from MongoDB.
    user_session = user_sessions.find_one({
        "_id": session_object_id
    })

    # Return an error if the session does not exist.
    if user_session is None:
        return jsonify({
            "error": "User session not found."
        }), 404

    # Retrieve the quiz only if it has been published.
    quiz = quizzes.find_one({
        "_id": quiz_object_id,
        "status": "published"
    })

    # Return an error if no published quiz exists with this ID.
    if quiz is None:
        return jsonify({
            "error": "Quiz not found."
        }), 404

    # Make sure exactly one answer was submitted for every question.
    if len(answers) != len(quiz["questions"]):
        return jsonify({
            "error": "An answer must be submitted for every question."
        }), 400

    # Check that every submitted answer is a non-empty string.
    for answer in answers:
        if not isinstance(answer, str) or not answer.strip():
            return jsonify({
                "error": "All questions must have a selected answer."
            }), 400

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
    result = quiz_attempts.insert_one(attempt)

    # Prepare the information to be stored in the leaderboard.
    # The quiz creator's username is stored in the "author" field.
    leaderboard_entry = {
        "quiz_id": quiz_object_id,
        "quiz_title": quiz["title"],
        "quiz_author": quiz["author"],
        "quiz_created_at": quiz["created_at"],
        "highest_score": score,
        "total_questions": len(quiz["questions"]),
        "achieved_by": user_session["username"],
        "achieved_at": completed_at
    }

    # Check whether this quiz already has a leaderboard entry.
    existing_entry = quiz_leaderboards.find_one({
        "quiz_id": quiz_object_id
    })

    # If this is the first completed attempt, create the leaderboard entry.
    if existing_entry is None:
        quiz_leaderboards.insert_one(leaderboard_entry)

    else:
        # Retrieve the date when the existing best score was achieved.
        existing_achieved_at = existing_entry["achieved_at"]

        # MongoDB may return dates without timezone information.
        # Interpret such dates as UTC to make the comparison safe.
        if existing_achieved_at.tzinfo is None:
            existing_achieved_at = existing_achieved_at.replace(
                tzinfo=timezone.utc
            )

        # Replace the leaderboard entry if the new score is higher,
        # or if the score is equal and the new attempt was earlier.
        if (
            score > existing_entry["highest_score"]
            or (
                score == existing_entry["highest_score"]
                and completed_at < existing_achieved_at
            )
        ):
            quiz_leaderboards.update_one(
                {"_id": existing_entry["_id"]},
                {"$set": leaderboard_entry}
            )

    # Return the result to Angular without exposing the correct answers.
    return jsonify({
        "message": "Quiz submitted successfully.",
        "attempt_id": str(result.inserted_id),
        "score": score,
        "total_questions": len(quiz["questions"])
    }), 201

@app.route("/api/leaderboards", methods=["GET"])
def get_leaderboards():
    """
    Retrieves all leaderboard entries.

    Sorts the entries by quiz creation date, with the newest quizzes
    first, and returns the information needed by the Angular frontend.

    Returns:
        200: All leaderboard entries successfully retrieved.
    """

    # Retrieve all leaderboard entries, newest quizzes first.
    leaderboard_entries = quiz_leaderboards.find().sort(
        "quiz_created_at", -1
    )

    # Prepare a list that can be converted into JSON.
    leaderboard_list = []

    # Go through each leaderboard document retrieved from MongoDB.
    for entry in leaderboard_entries:

        # Add the relevant leaderboard information to the response list.
        leaderboard_list.append({
            "quiz_id": str(entry["quiz_id"]),
            "quiz_title": entry["quiz_title"],
            "quiz_author": entry["quiz_author"],
            "quiz_created_at": entry["quiz_created_at"].isoformat(),
            "highest_score": entry["highest_score"],
            "total_questions": entry["total_questions"],
            "achieved_by": entry["achieved_by"],
            "achieved_at": entry["achieved_at"].isoformat()
        })

    # Send all leaderboard entries back to Angular as JSON.
    return jsonify({
        "leaderboards": leaderboard_list
    }), 200


# Start the Flask development server on port 5001.
# Debug mode enables automatic reloading and detailed error messages.
if __name__ == "__main__":
    app.run(debug=True, port=5001)
