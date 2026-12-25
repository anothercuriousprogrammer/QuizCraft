from datetime import datetime, timezone

from repositories.session_repository import SessionRepository


class SessionService:

    def __init__(self, session_repository: SessionRepository):
        """
        Initializes the service with a session repository.

        The repository handles database operations, while this service
        handles the business logic related to user sessions.
        """
        self.session_repository = session_repository

    def create_user_session(self, username: str):
        """
        Creates a new user session with the supplied username
        and the current UTC timestamp.

        Args:
            username: Username associated with the session.

        Raises:
            ValueError: If the username is invalid.

        Returns:
            The complete user session document saved in MongoDB.
        """

        # Validate that the username is a non-empty string.
        if not isinstance(username, str) or not username.strip():
            raise ValueError("A valid username is required.")

        # Remove unnecessary spaces from the beginning and end.
        username = username.strip()

        # Create the session document with the username
        # and the current UTC timestamp.
        session_document = {
            "username": username,
            "created_at": datetime.now(timezone.utc)
        }

        # Delegate saving the session document to the repository.
        # Return the complete document retrieved from MongoDB.
        return self.session_repository.create(session_document)