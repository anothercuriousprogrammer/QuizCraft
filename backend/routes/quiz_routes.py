
from flask import Blueprint, jsonify, request

from services.quiz_service import (
    QuizService,
    InvalidQuizDataError,
    UserSessionNotFoundError,
    QuizNotFoundError
)


def create_quiz_blueprint(quiz_service: QuizService):
    """
    Creates the Blueprint for quiz-related API routes.

    The routes handle HTTP requests and responses.
    The actual application logic is handled by QuizService.

    Args:
        quiz_service: The service responsible for quiz operations.

    Returns:
        A Flask Blueprint containing the quiz routes.
    """

    quiz_blueprint = Blueprint("quiz", __name__)

    # ---------------------------------------------------------
    # Create a new quiz
    # POST /api/quizzes
    # ---------------------------------------------------------
    @quiz_blueprint.route("/api/quizzes", methods=["POST"])
    def create_quiz():
        try:
            # Get the JSON data sent by Angular.
            data = request.get_json(silent=True)

            # Delegate quiz creation to the service.
            result = quiz_service.create_quiz(data)

            # Return the result with HTTP status 201 (Created).
            return jsonify(result), 201

        except InvalidQuizDataError as error:
            return jsonify({"error": str(error)}), 400

        except UserSessionNotFoundError as error:
            return jsonify({"error": str(error)}), 404

    # ---------------------------------------------------------
    # Save questions and publish a quiz
    # POST /api/quizzes/<quiz_id>/questions
    # ---------------------------------------------------------
    @quiz_blueprint.route(
        "/api/quizzes/<quiz_id>/questions",
        methods=["POST"]
    )
    def save_questions(quiz_id):
        try:
            data = request.get_json(silent=True)

            # Delegate question validation and saving to the service.
            result = quiz_service.save_questions(quiz_id, data)

            return jsonify(result), 200

        except InvalidQuizDataError as error:
            return jsonify({"error": str(error)}), 400

        except QuizNotFoundError as error:
            return jsonify({"error": str(error)}), 404

    # ---------------------------------------------------------
    # Retrieve the five most recently published quizzes
    # GET /api/quizzes/recent
    # ---------------------------------------------------------
    @quiz_blueprint.route("/api/quizzes/recent", methods=["GET"])
    def get_recent_quizzes():
        # The service handles retrieving and formatting the quizzes.
        result = quiz_service.get_recent_quizzes()

        return jsonify(result), 200

    # ---------------------------------------------------------
    # Retrieve one published quiz by its ID
    # GET /api/quizzes/<quiz_id>
    # ---------------------------------------------------------
    @quiz_blueprint.route("/api/quizzes/<quiz_id>", methods=["GET"])
    def get_quiz(quiz_id):
        try:
            # The service retrieves the quiz and prepares its questions.
            result = quiz_service.get_quiz(quiz_id)

            return jsonify(result), 200

        except InvalidQuizDataError as error:
            return jsonify({"error": str(error)}), 400

        except QuizNotFoundError as error:
            return jsonify({"error": str(error)}), 404

    return quiz_blueprint
