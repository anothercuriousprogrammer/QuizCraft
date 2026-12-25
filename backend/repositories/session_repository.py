
"""
Repository for user session database operations.

This module is responsible for communicating with
the MongoDB user_sessions collection.
"""


class SessionRepository:

    def __init__(self, collection):
        """
        Initializes the repository with a MongoDB collection.

        Args:
            collection: The MongoDB user_sessions collection.
        """

        # Store the collection so repository methods can use it.
        self.collection = collection

    def create(self, session_document):
        """
        Inserts a new user session into MongoDB.

        Args:
            session_document: The session document to insert.

        Returns:
            The complete session document saved in MongoDB.
        """

        # Insert the session document into MongoDB.
        result = self.collection.insert_one(session_document)

        # Retrieve the saved document using its generated ObjectId.
        saved_session = self.collection.find_one({
            "_id": result.inserted_id
        })

        return saved_session

    def find_by_id(self, session_id):
        """
        Retrieves a user session by its MongoDB ObjectId.

        Args:
            session_id: The MongoDB ObjectId of the session.

        Returns:
            The session document if found, otherwise None.
        """
        return self.collection.find_one({"_id": session_id})
    
