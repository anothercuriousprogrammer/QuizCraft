"""Tests for leaderboard updates triggered by quiz attempts."""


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
