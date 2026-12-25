from flask import Flask
from flask_cors import CORS

from database.collections import (
    user_sessions,
    quizzes,
    quiz_attempts,
    quiz_leaderboards
)

# Session imports
from repositories.session_repository import SessionRepository
from services.session_service import SessionService
from routes.session_routes import create_session_blueprint

# Quiz imports
from repositories.quiz_repository import QuizRepository
from services.quiz_service import QuizService
from routes.quiz_routes import create_quiz_blueprint

# Quiz attempt imports
from repositories.quiz_attempt_repository import QuizAttemptRepository
from services.quiz_attempt_service import QuizAttemptService
from routes.quiz_attempt_routes import create_quiz_attempt_blueprint

# Leaderboard imports
from repositories.leaderboard_repository import LeaderboardRepository
from services.leaderboard_service import LeaderboardService
from routes.leaderboard_routes import create_leaderboard_blueprint


def create_app(collections=None):
    """
    Creates and configures the Flask application.

    Uses the provided MongoDB collections or the default
    application collections if none are supplied.

    Args:
        collections: Optional dictionary containing MongoDB collections.

    Returns:
        The configured Flask application.
    """

    # Use the provided collections or the default MongoDB collections.
    if collections is None:
        collections = {
            "user_sessions": user_sessions,
            "quizzes": quizzes,
            "quiz_attempts": quiz_attempts,
            "quiz_leaderboards": quiz_leaderboards
        }

    # Create the Flask application.
    app = Flask(__name__)

    # Allow our Angular frontend to communicate with Flask.
    CORS(app, origins=["http://localhost:4200"])

    # ---------------------------------------------------------
    # Session initialization
    # ---------------------------------------------------------

    # Initialize the session repository and service.
    session_repository = SessionRepository(
        collections["user_sessions"]
    )
    session_service = SessionService(session_repository)

    # Create and register the session Blueprint.
    session_blueprint = create_session_blueprint(session_service)
    app.register_blueprint(session_blueprint)

    # ---------------------------------------------------------
    # Quiz initialization
    # ---------------------------------------------------------

    # Initialize the quiz repository and service.
    quiz_repository = QuizRepository(collections["quizzes"])

    quiz_service = QuizService(
        quiz_repository,
        session_repository
    )

    # Create and register the quiz Blueprint.
    quiz_blueprint = create_quiz_blueprint(quiz_service)
    app.register_blueprint(quiz_blueprint)

    # ---------------------------------------------------------
    # Leaderboard initialization
    # ---------------------------------------------------------

    # Initialize the leaderboard repository and service.
    leaderboard_repository = LeaderboardRepository(
        collections["quiz_leaderboards"]
    )

    leaderboard_service = LeaderboardService(
        leaderboard_repository
    )

    # Create and register the leaderboard Blueprint.
    leaderboard_blueprint = create_leaderboard_blueprint(
        leaderboard_service
    )
    app.register_blueprint(leaderboard_blueprint)

    # ---------------------------------------------------------
    # Quiz attempt initialization
    # ---------------------------------------------------------

    # Initialize the quiz attempt repository.
    quiz_attempt_repository = QuizAttemptRepository(
        collections["quiz_attempts"]
    )

    # Initialize the quiz attempt service.
    # It uses the quiz and session repositories, the attempt repository,
    # and the leaderboard service.
    quiz_attempt_service = QuizAttemptService(
        quiz_repository,
        session_repository,
        quiz_attempt_repository,
        leaderboard_service
    )

    # Create and register the quiz attempt Blueprint.
    quiz_attempt_blueprint = create_quiz_attempt_blueprint(
        quiz_attempt_service
    )
    app.register_blueprint(quiz_attempt_blueprint)

    return app


# Create the application using the default MongoDB collections.
app = create_app()


# ---------------------------------------------------------
# Start the Flask development server
# ---------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5001)
