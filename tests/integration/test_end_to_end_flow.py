import time
import json
import mysql.connector

def test_end_to_end_event_flow(client):
    payload = {
        "event_id": "550e8400-e29b-41d4-a716-446655440001",
        "user_id": "integration_user",
        "event_type": "user.login",
        "timestamp": "2023-10-27T10:30:00",
        "payload": {
            "device": "chrome"
        }
    }

    response = client.post(
        "/api/v1/activity-events",
        data=json.dumps(payload),
        content_type="application/json"
    )

    assert response.status_code == 202

    # Allow consumer to process
    time.sleep(5)

    db = mysql.connector.connect(
        host="localhost",
        user="app_user",
        password="app_password",
        database="activity_db"
    )

    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM activity_logs WHERE id=%s",
        (payload["event_id"],)
    )

    row = cursor.fetchone()
    assert row is not None
    assert row["user_id"] == payload["user_id"]
