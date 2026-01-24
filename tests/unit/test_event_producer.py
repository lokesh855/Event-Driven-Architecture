from unittest.mock import patch
from services.event_producer import publish_event


def test_publish_event_success():
    event = {
        "id": "123",
        "user_id": "user1",
        "event_type": "user.login",
        "timestamp": "2023-10-27T10:30:00",
        "payload": {}
    }

    with patch("services.event_producer.channel") as mock_channel:
        publish_event(event)
        mock_channel.basic_publish.assert_called_once()
