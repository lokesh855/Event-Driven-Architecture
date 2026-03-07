import json
import threading
import pika
from src.utils.mq_connection import get_rabbitmq_connection
from src.utils.logger import get_logger

logger = get_logger(__name__)

EXCHANGE_NAME = "activity_events_exchange"
EXCHANGE_TYPE = "topic"

def _async_publish(event: dict, routing_key: str):
    try:
        connection = get_rabbitmq_connection()
        channel = connection.channel()

        channel.exchange_declare(
            exchange=EXCHANGE_NAME,
            exchange_type=EXCHANGE_TYPE,
            durable=True
        )

        channel.basic_publish(
            exchange=EXCHANGE_NAME,
            routing_key=routing_key,
            body=json.dumps(event),
            properties=pika.BasicProperties(
                delivery_mode=2
            )
        )
        connection.close()
        logger.info(f"Event published successfully: {event.get('id')}", event_id=event.get('id'))
    except Exception as e:
        logger.error(f"Failed to publish event: {str(e)}", event_id=event.get('id'))

def publish_event(event: dict):
    # Determine routing key based on event_type
    event_type = event.get("event_type", "unknown")
    routing_key = f"activity.{event_type}"
    
    # Run publishing in a background thread to keep API responsive
    thread = threading.Thread(target=_async_publish, args=(event, routing_key))
    thread.daemon = True
    thread.start()
    logger.info(f"Event queued for publishing: {event.get('id')}")
