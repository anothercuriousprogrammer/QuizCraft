"""
API routes for user sessions.

This module handles HTTP requests related to
creating user sessions.
"""

from flask import Blueprint, jsonify, request

from services.session_service import SessionService


def create_session_blueprint(session_service: SessionService):
    """
    Creates the Blueprint containing user session routes.

    Args:
        session_service: Service responsible for session operations.

    Returns:
        A configured Flask Blueprint.
    """

    # Create a Blueprint to group the user session endpoints.
    session_bp = Blueprint("sessions", __name__)

    @session_bp.route("/api/user-sessions", methods=["POST"])
    def create_user_session():
        """
        Creates a new user session.

        Validates the HTTP request, delegates session creation
        to the service, and returns the generated username and session ID.

        Returns:
            201: Session successfully created.
            400: Request body is invalid.
        """

        # Read the JSON data sent by Angular.
        data = request.get_json(silent=True)

        # Check whether the request contains a valid JSON object.
        if not isinstance(data, dict):
            return jsonify({
                "error": "A JSON request body is required."
            }), 400

        # Retrieve the username from the request.
        username = data.get("username")

        # Delegate username validation and session creation
        # to the service layer.
        try:
            saved_session = session_service.create_user_session(username)

        except ValueError as error:
            # Convert the service validation error into an HTTP response.
            return jsonify({
                "error": str(error)
            }), 400


        # Return the complete saved session document to Angular.
        return jsonify({
            "session_id": str(saved_session["_id"]),
            "username": saved_session["username"]
        }), 201


    # Return the configured Blueprint to the application.
    return session_bp