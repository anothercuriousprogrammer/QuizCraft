
from pymongo import MongoClient


# MongoDB connection settings.
MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "quizcraft"


# Create one MongoDB client for the application.
client = MongoClient(MONGO_URI)

# Select the QuizCraft database.
db = client[DATABASE_NAME]


def get_database():
    """
    Returns the MongoDB database used by QuizCraft.

    """
    return db
