
class LeaderboardRepository:
    """
    Handles database operations related to quiz leaderboards.

    Provides methods for creating, retrieving and updating
    leaderboard documents in the MongoDB quiz_leaderboards collection.
    """

    def __init__(self, leaderboard_collection):
        """
        Initializes the repository with the MongoDB collection.

        Args:
            leaderboard_collection: The MongoDB collection used
                                    to store leaderboard entries.
        """
        self.leaderboard_collection = leaderboard_collection

    def find_by_quiz_id(self, quiz_id):
        """
        Retrieves the leaderboard entry for a specific quiz.

        Args:
            quiz_id: The MongoDB ObjectId of the quiz.

        Returns:
            The matching leaderboard document, or None.
        """
        return self.leaderboard_collection.find_one({
            "quiz_id": quiz_id
        })

    def create_entry(self, leaderboard_document):
        """
        Creates a new leaderboard entry.

        Args:
            leaderboard_document: The leaderboard data to save.

        Returns:
            The MongoDB InsertOneResult.
        """
        return self.leaderboard_collection.insert_one(leaderboard_document)

    def update_entry(self, entry_id, leaderboard_document):
        """
        Updates an existing leaderboard entry.

        Args:
            entry_id: The MongoDB ObjectId of the leaderboard document.
            leaderboard_document: The new leaderboard data.

        Returns:
            The MongoDB UpdateResult.
        """
        return self.leaderboard_collection.update_one(
            {"_id": entry_id},
            {"$set": leaderboard_document}
        )

    def find_all_sorted(self):
        """
        Retrieves all leaderboard entries, newest quizzes first.

        Returns:
            A MongoDB cursor containing the sorted leaderboard documents.
        """
        return self.leaderboard_collection.find().sort(
            "quiz_created_at", -1
        )
