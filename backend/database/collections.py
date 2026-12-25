from database.connection import get_database


"""
Provides access to the MongoDB collections used by QuizCraft.
"""

# Get the database used by the application.
db = get_database()

# Get the collections used by the application.
user_sessions = db["user_sessions"]
quizzes = db["quizzes"]
quiz_attempts = db["quiz_attempts"]
quiz_leaderboards = db["quiz_leaderboards"]