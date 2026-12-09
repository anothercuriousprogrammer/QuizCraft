
from bson import ObjectId
import pytest
from datetime import datetime, timedelta, timezone

def test_create_quiz(client, mongo_db, user_session):
    """Tests whether a quiz can be created successfully."""

    response = client.post(
        "/api/quizzes",
        json={
            "title": "Python Basics",
            "description": "A quiz about Python.",
            "user_session_id": user_session
        }
    )

    assert response.status_code == 201

    data = response.get_json()

    assert "quiz_id" in data
    assert data["status"] == "draft"

    # Retrieve the quiz from the simulated database.
    saved_quiz = mongo_db["quizzes"].find_one({
        "_id": ObjectId(data["quiz_id"])
    })

    assert saved_quiz is not None
    assert saved_quiz["title"] == "Python Basics"
    assert saved_quiz["description"] == "A quiz about Python."
    assert saved_quiz["author"] == "Alice"
    assert saved_quiz["status"] == "draft"


def test_create_quiz_without_title(client, user_session):
    """Tests whether a quiz without a title is rejected."""

    response = client.post(
        "/api/quizzes",
        json={
            "description": "A quiz about Python.",
            "user_session_id": user_session
        }
    )

    assert response.status_code == 400


def test_create_quiz_with_empty_title(client, user_session):
    """Tests whether a quiz with an empty title is rejected."""

    response = client.post(
        "/api/quizzes",
        json={
            "title": "   ",
            "description": "A quiz about Python.",
            "user_session_id": user_session
        }
    )

    assert response.status_code == 400


def test_create_quiz_without_description(client, user_session):
    """Tests whether a quiz without a description is rejected."""

    response = client.post(
        "/api/quizzes",
        json={
            "title": "Python Basics",
            "user_session_id": user_session
        }
    )

    assert response.status_code == 400


def test_create_quiz_without_session_id(client):
    """Tests whether a quiz without a session ID is rejected."""

    response = client.post(
        "/api/quizzes",
        json={
            "title": "Python Basics",
            "description": "A quiz about Python."
        }
    )

    assert response.status_code == 400


def test_create_quiz_with_invalid_session_id(client):
    """Tests whether an incorrectly formatted session ID is rejected."""

    response = client.post(
        "/api/quizzes",
        json={
            "title": "Python Basics",
            "description": "A quiz about Python.",
            "user_session_id": "invalid-id"
        }
    )

    assert response.status_code == 400


def test_create_quiz_with_nonexistent_session(client):
    """Tests whether a quiz cannot be created for a nonexistent session."""

    nonexistent_session_id = str(ObjectId())

    response = client.post(
        "/api/quizzes",
        json={
            "title": "Python Basics",
            "description": "A quiz about Python.",
            "user_session_id": nonexistent_session_id
        }
    )

    assert response.status_code == 404


def test_create_quiz_trims_whitespace(client, mongo_db, user_session):
    """Tests whether unnecessary whitespace is removed from quiz fields."""

    response = client.post(
        "/api/quizzes",
        json={
            "title": "  Python Basics  ",
            "description": "  A quiz about Python.  ",
            "user_session_id": user_session
        }
    )

    assert response.status_code == 201

    data = response.get_json()

    saved_quiz = mongo_db["quizzes"].find_one({
        "_id": ObjectId(data["quiz_id"])
    })

    assert saved_quiz["title"] == "Python Basics"
    assert saved_quiz["description"] == "A quiz about Python."


def test_add_quiz_questions(client, mongo_db, draft_quiz):
    """
    Tests whether questions can be added to an existing draft quiz.

    Verifies that the questions are saved correctly
    and that the quiz status changes to published.
    """

    # Prepare the questions to be added to the quiz.
    questions = [
        {
            "question_text": "  What is Python?  ",
            "correct_answer": "  A programming language  ",
            "incorrect_answers": [
                " A database ",
                " An operating system "
            ]
        }
    ]

    # Send the questions to the backend.
    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={"questions": questions}
    )

    # Check that the request was successful.
    assert response.status_code == 200

    # Check the response data.
    data = response.get_json()
    assert data["quiz_id"] == draft_quiz
    assert data["question_count"] == 1

    # Retrieve the updated quiz from the simulated database.
    saved_quiz = mongo_db["quizzes"].find_one({
        "_id": ObjectId(draft_quiz)
    })

    # Verify that the quiz has been published.
    assert saved_quiz["status"] == "published"

    # Verify that the questions were saved correctly.
    assert saved_quiz["questions"] == [
        {
            "question_text": "What is Python?",
            "correct_answer": "A programming language",
            "incorrect_answers": [
                "A database",
                "An operating system"
            ]
        }
    ]


def test_add_quiz_questions_with_empty_list(client, draft_quiz):
    """Tests whether an empty questions list is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={"questions": []}
    )

    assert response.status_code == 400


def test_add_quiz_questions_without_questions_field(client, draft_quiz):
    """Tests whether a request without the questions field is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={}
    )

    assert response.status_code == 400


def test_add_quiz_question_with_empty_question_text(client, draft_quiz):
    """Tests whether a question with empty text is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "question_text": "   ",
                "correct_answer": "A programming language",
                "incorrect_answers": ["A database"]
            }]
        }
    )

    assert response.status_code == 400


def test_add_quiz_question_without_question_text(client, draft_quiz):
    """Tests whether a question without question_text is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "correct_answer": "A programming language",
                "incorrect_answers": ["A database"]
            }]
        }
    )

    assert response.status_code == 400


def test_add_quiz_question_with_empty_correct_answer(client, draft_quiz):
    """Tests whether a question with an empty correct answer is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "question_text": "What is Python?",
                "correct_answer": "   ",
                "incorrect_answers": ["A database"]
            }]
        }
    )

    assert response.status_code == 400


def test_add_quiz_question_without_correct_answer(client, draft_quiz):
    """Tests whether a question without correct_answer is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "question_text": "What is Python?",
                "incorrect_answers": ["A database"]
            }]
        }
    )

    assert response.status_code == 400


def test_add_quiz_question_without_incorrect_answers(client, draft_quiz):
    """Tests whether a question without incorrect_answers is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "question_text": "What is Python?",
                "correct_answer": "A programming language"
            }]
        }
    )

    assert response.status_code == 400


def test_add_quiz_question_with_empty_incorrect_answers(client, draft_quiz):
    """Tests whether an empty incorrect_answers list is rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "question_text": "What is Python?",
                "correct_answer": "A programming language",
                "incorrect_answers": []
            }]
        }
    )

    assert response.status_code == 400


def test_add_quiz_question_with_only_empty_incorrect_answers(client, draft_quiz):
    """Tests whether incorrect answers containing only whitespace are rejected."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "question_text": "What is Python?",
                "correct_answer": "A programming language",
                "incorrect_answers": ["   ", "  "]
            }]
        }
    )

    assert response.status_code == 400


def test_add_quiz_question_with_invalid_incorrect_answers_type(client, draft_quiz):
    """Tests whether incorrect_answers must be a list."""

    response = client.post(
        f"/api/quizzes/{draft_quiz}/questions",
        json={
            "questions": [{
                "question_text": "What is Python?",
                "correct_answer": "A programming language",
                "incorrect_answers": "A database"
            }]
        }
    )

    assert response.status_code == 400


def test_get_recent_quizzes_with_no_published_quizzes(client):
    """
    Tests whether an empty list is returned when no quizzes are published.
    """

    # Request the recent quizzes.
    response = client.get("/api/quizzes/recent")

    # Verify that the request was successful.
    assert response.status_code == 200

    # Verify that no quizzes were returned.
    assert response.get_json()["quizzes"] == []


def test_get_recent_quizzes(client, published_quizzes):
    """
    Tests whether the five most recent published quizzes are returned.

    Also verifies that the quizzes are sorted from newest to oldest.
    """

    # Request the recent quizzes.
    response = client.get("/api/quizzes/recent")

    # Verify that the request was successful.
    assert response.status_code == 200

    # Retrieve the quizzes from the response.
    quizzes = response.get_json()["quizzes"]

    # Verify that exactly five quizzes were returned.
    assert len(quizzes) == 5

    # Verify that the quizzes are sorted from newest to oldest.
    assert [quiz["title"] for quiz in quizzes] == [
        "Python Basics",
        "Java Fundamentals",
        "Web Development",
        "Database Basics",
        "Angular Essentials"
    ]

    # Verify that every quiz contains the expected response fields.
    for quiz in quizzes:
        assert "quiz_id" in quiz
        assert "title" in quiz
        assert "author" in quiz
        assert "created_at" in quiz

    # Verify that the returned quiz IDs match the fixture.
    assert [quiz["quiz_id"] for quiz in quizzes] == published_quizzes[:5]


def test_get_published_quiz(client, published_quizzes):
    """
    Tests whether a published quiz can be retrieved successfully.

    Also verifies that all answer options are returned,
    but the correct answers are not exposed separately.
    """

    # Request the first published quiz.
    response = client.get(f"/api/quizzes/{published_quizzes[0]}")

    # Verify that the request was successful.
    assert response.status_code == 200

    # Retrieve the quiz data from the response.
    quiz = response.get_json()

    # Verify the basic quiz information.
    assert quiz["quiz_id"] == published_quizzes[0]
    assert quiz["title"] == "Python Basics"
    assert quiz["author"] == "Alice"

    # Verify that both questions are returned.
    assert len(quiz["questions"]) == 2

    # Define the expected answer options for each question.
    expected_options = [
        {
            "A programming language",
            "A database",
            "An operating system"
        },
        {
            "def",
            "function",
            "func"
        }
    ]

    # Check the returned questions and their answer options.
    for index, question in enumerate(quiz["questions"]):

        # Verify that the question text is included.
        assert "question_text" in question

        # Verify that all three answer options are included.
        assert len(question["options"]) == 3
        assert set(question["options"]) == expected_options[index]

        # Verify that the correct answer is not exposed separately.
        assert "correct_answer" not in question


def test_get_quiz_with_invalid_id(client):
    """
    Tests whether an invalid quiz ID is rejected.
    """

    # Request a quiz using an invalid ID.
    response = client.get("/api/quizzes/invalid-id")

    # Verify that the request was rejected.
    assert response.status_code == 400


def test_get_nonexistent_quiz(client):
    """
    Tests whether a valid but nonexistent quiz ID returns a 404 error.
    """

    # Use a valid ObjectId format that does not exist in the database.
    nonexistent_id = "000000000000000000000000"

    # Request the nonexistent quiz.
    response = client.get(f"/api/quizzes/{nonexistent_id}")

    # Verify that the quiz was not found.
    assert response.status_code == 404


def test_get_draft_quiz(client, draft_quiz):
    """
    Tests whether unpublished quizzes cannot be retrieved.
    """

    # Request the existing draft quiz.
    response = client.get(f"/api/quizzes/{draft_quiz}")

    # Verify that the quiz is not available to players.
    assert response.status_code == 404


def test_submit_quiz_attempt(client, mongo_db, published_quizzes, user_session):
    """
    Tests whether a completed quiz attempt is evaluated and stored correctly.

    Also verifies that the leaderboard is created for the first attempt.
    """

    # Retrieve the ID of the first published quiz.
    quiz_id = published_quizzes[0]

    # Submit the correct answers to both questions.
    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": user_session,
            "answers": [
                "A programming language",
                "def"
            ]
        }
    )

    # Verify that the attempt was successfully submitted.
    assert response.status_code == 201

    # Retrieve the response data.
    data = response.get_json()

    # Verify the returned score and total number of questions.
    assert data["score"] == 2
    assert data["total_questions"] == 2
    assert "attempt_id" in data

    # Verify that the completed attempt was stored in MongoDB.
    attempt = mongo_db["quiz_attempts"].find_one({
        "quiz_title": "Python Basics"
    })

    assert attempt is not None
    assert attempt["username"] == "Alice"
    assert attempt["score"] == 2
    assert attempt["total_questions"] == 2

    # Verify that a leaderboard entry was created.
    leaderboard = mongo_db["quiz_leaderboards"].find_one({
        "quiz_title": "Python Basics"
    })

    assert leaderboard is not None
    assert leaderboard["highest_score"] == 2
    assert leaderboard["achieved_by"] == "Alice"


def test_submit_quiz_attempt_with_invalid_quiz_id(client, user_session):
    """Tests whether an invalid quiz ID is rejected."""

    response = client.post(
        "/api/quizzes/invalid-id/attempts",
        json={
            "user_session_id": user_session,
            "answers": ["A programming language", "def"]
        }
    )

    assert response.status_code == 400


def test_submit_quiz_attempt_with_invalid_session_id(
    client, published_quizzes
):
    """Tests whether an invalid user session ID is rejected."""

    quiz_id = published_quizzes[0]

    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": "invalid-id",
            "answers": ["A programming language", "def"]
        }
    )

    assert response.status_code == 400


def test_submit_quiz_attempt_without_answers(
    client, published_quizzes, user_session
):
    """Tests whether a submission without answers is rejected."""

    quiz_id = published_quizzes[0]

    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": user_session
        }
    )

    assert response.status_code == 400


def test_submit_quiz_attempt_with_incomplete_answers(
    client, published_quizzes, user_session
):
    """Tests whether a submission with too few answers is rejected."""

    quiz_id = published_quizzes[0]

    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": user_session,
            "answers": ["A programming language"]
        }
    )

    assert response.status_code == 400


def test_submit_quiz_attempt_with_empty_answer(
    client, published_quizzes, user_session
):
    """Tests whether an empty answer is rejected."""

    quiz_id = published_quizzes[0]

    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": user_session,
            "answers": ["A programming language", "  "]
        }
    )

    assert response.status_code == 400


def test_leaderboard_updates_with_higher_score(
    client, mongo_db, published_quizzes, user_session
):
    """Tests whether a higher score replaces the existing leaderboard entry."""

    quiz_id = published_quizzes[0]

    # Create a second user session for Bob.
    bob_session = mongo_db["user_sessions"].insert_one({
        "username": "Bob"
    })

    # Alice submits one correct answer.
    client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": user_session,
            "answers": ["A database", "def"]
        }
    )

    # Bob submits two correct answers.
    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": str(bob_session.inserted_id),
            "answers": ["A programming language", "def"]
        }
    )

    assert response.status_code == 201
    assert response.get_json()["score"] == 2

    # Verify that Bob replaced Alice on the leaderboard.
    leaderboard = mongo_db["quiz_leaderboards"].find_one({
        "quiz_title": "Python Basics"
    })

    assert leaderboard["highest_score"] == 2
    assert leaderboard["achieved_by"] == "Bob"


def test_leaderboard_ignores_lower_score(
    client, mongo_db, published_quizzes, user_session
):
    """Tests whether a lower score leaves the existing entry unchanged."""

    quiz_id = published_quizzes[0]

    # Create a second user session for Bob.
    bob_session = mongo_db["user_sessions"].insert_one({
        "username": "Bob"
    })

    # Alice achieves the maximum score.
    client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": user_session,
            "answers": ["A programming language", "def"]
        }
    )

    # Bob achieves only one point.
    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": str(bob_session.inserted_id),
            "answers": ["A database", "def"]
        }
    )

    assert response.status_code == 201
    assert response.get_json()["score"] == 1

    # Verify that Alice's result remains on the leaderboard.
    leaderboard = mongo_db["quiz_leaderboards"].find_one({
        "quiz_title": "Python Basics"
    })

    assert leaderboard["highest_score"] == 2
    assert leaderboard["achieved_by"] == "Alice"


def test_leaderboard_keeps_earliest_achiever_in_tie(
    client, mongo_db, published_quizzes, user_session
):
    """Tests whether the earliest achiever keeps the leaderboard entry in a tie."""

    quiz_id = published_quizzes[0]

    # Create a second user session for Bob.
    bob_session = mongo_db["user_sessions"].insert_one({
        "username": "Bob"
    })

    # Alice achieves the maximum score first.
    client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": user_session,
            "answers": ["A programming language", "def"]
        }
    )

    # Bob achieves the same score afterwards.
    response = client.post(
        f"/api/quizzes/{quiz_id}/attempts",
        json={
            "user_session_id": str(bob_session.inserted_id),
            "answers": ["A programming language", "def"]
        }
    )

    assert response.status_code == 201
    assert response.get_json()["score"] == 2

    # Verify that Alice remains the earliest achiever.
    leaderboard = mongo_db["quiz_leaderboards"].find_one({
        "quiz_title": "Python Basics"
    })

    assert leaderboard["highest_score"] == 2
    assert leaderboard["achieved_by"] == "Alice"
