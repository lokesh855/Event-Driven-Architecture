from services.data_service import save_activity_event
from unittest.mock import patch

def test_save_activity_event():
    event = {
        "id": "123",
        "user_id": "user1",
        "event_type": "user.login",
        "timestamp": "2023-10-27 10:30:00",
        "source_ip": "127.0.0.1",
        "payload": {}
    }

    with patch("services.data_service.get_db_connection") as mock_db:
        conn = mock_db.return_value
        cursor = conn.cursor.return_value

        save_activity_event(event)

        cursor.execute.assert_called_once()
        conn.commit.assert_called_once()
