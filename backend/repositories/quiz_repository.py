
class QuizRepository:
    """
    Handles database operations related to quizzes.

    Provides methods for creating, retrieving and updating
    quiz documents in the MongoDB quizzes collection.
    """

    def __init__(self, quiz_collection):
        """
        Initializes the repository with the MongoDB collection.

        Args:
            quiz_collection: The MongoDB collection used to store quizzes.
        """

        # Store the injected MongoDB collection for use by repository methods.
        self.quiz_collection = quiz_collection

    def create_quiz(self, quiz_document):
        """
        Inserts a new quiz document into MongoDB.

        Args:
            quiz_document: The quiz document to be stored.

        Returns:
            The MongoDB InsertOneResult containing the inserted document ID.
        """

        # Insert the quiz document into the collection.
        return self.quiz_collection.insert_one(quiz_document)

    def find_by_id(self, quiz_id):
        """
        Retrieves a quiz by its MongoDB ObjectId.

        Args:
            quiz_id: The MongoDB ObjectId of the quiz.

        Returns:
            The quiz document if found, otherwise None.
        """

        # Retrieve the quiz with the specified ID.
        return self.quiz_collection.find_one({
            "_id": quiz_id
        })

    def update_questions(self, quiz_id, questions):
        """
        Updates a quiz with its questions and publishes it.

        Args:
            quiz_id: The MongoDB ObjectId of the quiz.
            questions: The validated list of quiz questions.

        Returns:
            The MongoDB UpdateResult containing the update information.
        """

        # Save the questions and change the quiz status to published.
        return self.quiz_collection.update_one(
            {"_id": quiz_id},
            {
                "$set": {
                    "questions": questions,
                    "status": "published"
                }
            }
        )

    def find_recent_published(self, limit):
        """
        Retrieves the most recently created published quizzes.

        Args:
            limit: Maximum number of quizzes to retrieve.

        Returns:
            A cursor containing the matching quiz documents.
        """

        # Retrieve published quizzes, newest first, up to the specified limit.
        return self.quiz_collection.find(
            {"status": "published"}
        ).sort(
            "created_at", -1
        ).limit(limit)

    def find_published_by_id(self, quiz_id):
        """
        Retrieves a quiz by its ID only if it has been published.

        Args:
            quiz_id: The MongoDB ObjectId of the quiz.

        Returns:
            The published quiz document if found, otherwise None.
        """

        # Retrieve the quiz only if its ID matches and it is published.
        return self.quiz_collection.find_one({
            "_id": quiz_id,
            "status": "published"
        })
