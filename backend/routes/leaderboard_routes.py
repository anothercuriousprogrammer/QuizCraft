
from flask import Blueprint, jsonify

from services.leaderboard_service import LeaderboardService


def create_leaderboard_blueprint(leaderboard_service: LeaderboardService):
    """
    Creates the Blueprint for leaderboard API routes.

    The routes handle HTTP requests and responses.
    The actual application logic is handled by LeaderboardService.

    Args:
        leaderboard_service: The service responsible for leaderboards.

    Returns:
        A Flask Blueprint containing the leaderboard routes.
    """

    leaderboard_blueprint = Blueprint("leaderboard", __name__)

    # ---------------------------------------------------------
    # Retrieve all leaderboard entries
    # GET /api/leaderboards
    # ---------------------------------------------------------
    @leaderboard_blueprint.route(
        "/api/leaderboards",
        methods=["GET"]
    )
    def get_leaderboards():
        # Retrieve and format leaderboard entries through the service.
        result = leaderboard_service.get_leaderboards()

        return jsonify(result), 200

    return leaderboard_blueprint
