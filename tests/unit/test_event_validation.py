import json
from api.controllers import create_activity_event

def test_invalid_json(client):
    response = client.post(
        "/api/v1/activity-events",
        data="not-json",
        content_type="application/json"
    )
    assert response.status_code == 400


def test_missing_required_fields(client):
    payload = {
        "event_id": "123",
        "event_type": "user.login"
    }

    response = client.post(
        "/api/v1/activity-events",
        data=json.dumps(payload),
        content_type="application/json"
    )

    assert response.status_code == 400
    assert "errors" in response.json


def test_invalid_timestamp(client):
    payload = {
        "event_id": "550e8400-e29b-41d4-a716-446655440000",
        "user_id": "user_1",
        "event_type": "user.login",
        "timestamp": "invalid-time"
    }

    response = client.post(
        "/api/v1/activity-events",
        data=json.dumps(payload),
        content_type="application/json"
    )

    assert response.status_code == 400
