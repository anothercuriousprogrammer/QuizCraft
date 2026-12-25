
from flask import Blueprint, jsonify, request

from services.quiz_attempt_service import (
    QuizAttemptService,
    InvalidQuizAttemptDataError,
    UserSessionNotFoundError,
    QuizNotFoundError
)


def create_quiz_attempt_blueprint(quiz_attempt_service: QuizAttemptService):
    """
    Creates the Blueprint for quiz-attempt API routes.

    The routes handle HTTP requests and responses.
    The actual application logic is handled by QuizAttemptService.

    Args:
        quiz_attempt_service: The service responsible for quiz attempts.

    Returns:
        A Flask Blueprint containing the quiz-attempt routes.
    """

    quiz_attempt_blueprint = Blueprint("quiz_attempt", __name__)

    # ---------------------------------------------------------
    # Submit a completed quiz attempt
    # POST /api/quizzes/<quiz_id>/attempts
    # ---------------------------------------------------------
    @quiz_attempt_blueprint.route(
        "/api/quizzes/<quiz_id>/attempts",
        methods=["POST"]
    )
    def submit_quiz_attempt(quiz_id):
        try:
            # Get the JSON data sent by Angular.
            data = request.get_json(silent=True)

            # Delegate validation, scoring and saving to the service.
            result = quiz_attempt_service.submit_attempt(quiz_id, data)

            # Return HTTP status 201 (Created).
            return jsonify(result), 201

        except InvalidQuizAttemptDataError as error:
            return jsonify({"error": str(error)}), 400

        except UserSessionNotFoundError as error:
            return jsonify({"error": str(error)}), 404

        except QuizNotFoundError as error:
            return jsonify({"error": str(error)}), 404

    return quiz_attempt_blueprint
