
import pytest
import mongomock
from datetime import datetime, timedelta, timezone

import app as app_module


@pytest.fixture
def mongo_db():
    """
    Provides an isolated, simulated MongoDB database for each test.

    Replaces the collections used by the Flask application
    with mongomock collections.

    Restores the original collections after the test finishes.
    """

    # Save the original MongoDB collections.
    original_collections = {
        "user_sessions": app_module.user_sessions,
        "quizzes": app_module.quizzes,
        "quiz_attempts": app_module.quiz_attempts,
        "quiz_leaderboards": app_module.quiz_leaderboards
    }

    # Create a simulated MongoDB client.
    mock_client = mongomock.MongoClient()

    # Create a separate database for testing.
    test_db = mock_client["quizcraft_v2_test"]

    # Replace the application's collections with test collections.
    app_module.user_sessions = test_db["user_sessions"]
    app_module.quizzes = test_db["quizzes"]
    app_module.quiz_attempts = test_db["quiz_attempts"]
    app_module.quiz_leaderboards = test_db["quiz_leaderboards"]

    # Provide the test database to the test.
    yield test_db

    # Restore the original collections after the test.
    app_module.user_sessions = original_collections["user_sessions"]
    app_module.quizzes = original_collections["quizzes"]
    app_module.quiz_attempts = original_collections["quiz_attempts"]
    app_module.quiz_leaderboards = original_collections["quiz_leaderboards"]

    # Close the simulated MongoDB connection.
    mock_client.close()


@pytest.fixture
def client(mongo_db):
    """
    Provides a Flask test client.

    Allows tests to send HTTP requests to the Flask application
    without starting the development server.
    """

    # Enable Flask testing mode.
    app_module.app.config.update(TESTING=True)

    # Create and provide the Flask test client.
    with app_module.app.test_client() as test_client:
        yield test_client


@pytest.fixture
def user_session(mongo_db):
    """
    Creates a test user session in the simulated MongoDB database.

    Returns the session ID as a string.
    """

    result = mongo_db["user_sessions"].insert_one({
        "username": "Alice"
    })

    return str(result.inserted_id)


@pytest.fixture
def draft_quiz(client, user_session):
    """
    Creates a draft quiz for tests that require an existing draft quiz.

    Returns the quiz ID as a string.
    """

    # Create a draft quiz using the existing API endpoint.
    response = client.post(
        "/api/quizzes",
        json={
            "title": "Python Basics",
            "description": "A quiz about Python.",
            "user_session_id": user_session
        }
    )

    # Make sure the quiz was successfully created.
    assert response.status_code == 201

    # Return the generated quiz ID.
    return response.get_json()["quiz_id"]


@pytest.fixture
def published_quizzes(mongo_db):
    """
    Creates seven published quizzes with questions and different authors.

    Returns their IDs as a list of strings.
    """

    # Generate a starting timestamp.
    now = datetime.now(timezone.utc)

    # Define the quiz data.
    quiz_data = [
        {
            "title": "Python Basics",
            "description": "Introduction to Python.",
            "author": "Alice",
            "questions": [
                {
                    "question_text": "What is Python?",
                    "correct_answer": "A programming language",
                    "incorrect_answers": ["A database", "An operating system"]
                },
                {
                    "question_text": "Which keyword defines a function?",
                    "correct_answer": "def",
                    "incorrect_answers": ["function", "func"]
                }
            ]
        },
        {
            "title": "Java Fundamentals",
            "description": "Learn Java basics.",
            "author": "Bob",
            "questions": [
                {
                    "question_text": "Which keyword creates a class in Java?",
                    "correct_answer": "class",
                    "incorrect_answers": ["def", "function"]
                },
                {
                    "question_text": "Which type stores whole numbers?",
                    "correct_answer": "int",
                    "incorrect_answers": ["String", "boolean"]
                }
            ]
        },
        {
            "title": "Web Development",
            "description": "HTML, CSS and JavaScript.",
            "author": "Charlie",
            "questions": [
                {
                    "question_text": "What does HTML stand for?",
                    "correct_answer": "HyperText Markup Language",
                    "incorrect_answers": ["HighText Machine Language", "Hyper Transfer Markup Language"]
                },
                {
                    "question_text": "Which language styles web pages?",
                    "correct_answer": "CSS",
                    "incorrect_answers": ["SQL", "Python"]
                }
            ]
        },
        {
            "title": "Database Basics",
            "description": "Introduction to databases.",
            "author": "Alice",
            "questions": [
                {
                    "question_text": "What does SQL stand for?",
                    "correct_answer": "Structured Query Language",
                    "incorrect_answers": ["Simple Query Language", "Standard Question Language"]
                },
                {
                    "question_text": "Which database is document-oriented?",
                    "correct_answer": "MongoDB",
                    "incorrect_answers": ["MySQL", "SQLite"]
                }
            ]
        },
        {
            "title": "Angular Essentials",
            "description": "Getting started with Angular.",
            "author": "David",
            "questions": [
                {
                    "question_text": "Which language is Angular primarily built with?",
                    "correct_answer": "TypeScript",
                    "incorrect_answers": ["Python", "Java"]
                },
                {
                    "question_text": "Which decorator defines an Angular component?",
                    "correct_answer": "@Component",
                    "incorrect_answers": ["@Injectable", "@Module"]
                }
            ]
        },
        {
            "title": "Flask Fundamentals",
            "description": "Building APIs with Flask.",
            "author": "Bob",
            "questions": [
                {
                    "question_text": "Which language is Flask written in?",
                    "correct_answer": "Python",
                    "incorrect_answers": ["Java", "C#"]
                },
                {
                    "question_text": "Which method is commonly used to handle GET requests?",
                    "correct_answer": "GET",
                    "incorrect_answers": ["POST", "DELETE"]
                }
            ]
        },
        {
            "title": "Git Basics",
            "description": "Version control with Git.",
            "author": "Charlie",
            "questions": [
                {
                    "question_text": "Which command creates a new Git repository?",
                    "correct_answer": "git init",
                    "incorrect_answers": ["git start", "git create"]
                },
                {
                    "question_text": "Which command uploads local commits to a remote repository?",
                    "correct_answer": "git push",
                    "incorrect_answers": ["git pull", "git fetch"]
                }
            ]
        }
    ]

    # Add a creation date and published status to each quiz.
    for i, quiz in enumerate(quiz_data):
        quiz["created_at"] = now - timedelta(minutes=i)
        quiz["status"] = "published"

    # Insert all quizzes into the simulated database.
    result = mongo_db["quizzes"].insert_many(quiz_data)

    # Return the generated quiz IDs.
    return [str(quiz_id) for quiz_id in result.inserted_ids]


