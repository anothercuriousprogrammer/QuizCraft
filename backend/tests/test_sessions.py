"""
Tests for the user session API endpoint.
"""

from bson import ObjectId


def test_create_user_session(client, mongo_db):
    """
    A valid username should create a new user session.
    """

    # Send a POST request to create a session.
    response = client.post(
        "/api/user-sessions",
        json={"username": "Alice"}
    )

    # Check that the request was successful.
    assert response.status_code == 201

    # Read the JSON response.
    response_data = response.get_json()

    # Check that the response contains the expected information.
    assert "session_id" in response_data
    assert response_data["username"] == "Alice"

    # Check that the session was actually stored in the database.
    saved_session = mongo_db["user_sessions"].find_one({
        "_id": ObjectId(response_data["session_id"])
    })

    assert saved_session is not None
    assert saved_session["username"] == "Alice"
    assert "created_at" in saved_session


def test_create_user_session_with_empty_username(client, mongo_db):
    """
    An empty username should be rejected.
    """

    # Send a POST request with an empty username.
    response = client.post(
        "/api/user-sessions",
        json={"username": ""}
    )

    # Check that the request was rejected.
    assert response.status_code == 400

    # Check that the expected error message is returned.
    assert response.get_json()["error"] == "A valid username is required."

    # Make sure no session was created.
    assert mongo_db["user_sessions"].count_documents({}) == 0


def test_create_user_session_without_username(client, mongo_db):
    """
    A request without a username should be rejected.
    """

    # Send a POST request without the username field.
    response = client.post(
        "/api/user-sessions",
        json={}
    )

    # Check that the request was rejected.
    assert response.status_code == 400

    # Make sure no session was created.
    assert mongo_db["user_sessions"].count_documents({}) == 0


def test_create_multiple_sessions_with_same_username(client, mongo_db):
    """
    Multiple sessions with the same username should be allowed.
    """

    # Create the first session.
    first_response = client.post(
        "/api/user-sessions",
        json={"username": "Alice"}
    )

    # Create another session using the same username.
    second_response = client.post(
        "/api/user-sessions",
        json={"username": "Alice"}
    )

    # Both requests should be successful.
    assert first_response.status_code == 201
    assert second_response.status_code == 201

    # Each session should receive its own ID.
    first_id = first_response.get_json()["session_id"]
    second_id = second_response.get_json()["session_id"]

    assert first_id != second_id

    # Both sessions should be stored in the database.
    assert mongo_db["user_sessions"].count_documents({}) == 2
