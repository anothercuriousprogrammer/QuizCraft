"""Tests for the quiz attempt API endpoint."""

from bson import ObjectId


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
        "_id": ObjectId(data["attempt_id"])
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
