
class QuizAttemptRepository:
    """
    Handles database operations related to quiz attempts.

    Provides methods for saving completed quiz attempts
    in the MongoDB quiz_attempts collection.
    """

    def __init__(self, quiz_attempt_collection):
        """
        Initializes the repository with the MongoDB collection.

        Args:
            quiz_attempt_collection: The MongoDB collection used
                                     to store quiz attempts.
        """
        self.quiz_attempt_collection = quiz_attempt_collection

    def create_attempt(self, attempt_document):
        """
        Saves a completed quiz attempt in MongoDB.

        Args:
            attempt_document: The document containing the attempt data.

        Returns:
            The MongoDB InsertOneResult.
        """
        return self.quiz_attempt_collection.insert_one(attempt_document)
