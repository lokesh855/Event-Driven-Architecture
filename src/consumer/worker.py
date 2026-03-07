import json
import os
import time
import pika
from src.utils.mq_connection import get_rabbitmq_connection
from src.services.data_service import save_activity_event
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Constants from environment or defaults
EXCHANGE_NAME = "activity_events_exchange"
EXCHANGE_TYPE = "topic"
QUEUE_NAME = "activity_events"
DLX_NAME = "activity_events_dlx"
DLQ_NAME = "activity_events_dlq"
RETRY_LIMIT = int(os.getenv("RABBITMQ_RETRY_LIMIT", 3))

def callback(ch, method, properties, body):
    event = json.loads(body)
    event_id = event.get("id", "unknown")
    
    # Get retry count from headers
    headers = properties.headers or {}
    retry_count = headers.get("x-retry-count", 0)
    
    try:
        logger.info(f"Processing event: {event_id}", event_id=event_id, retry_count=retry_count)
        save_activity_event(event)
        ch.basic_ack(delivery_tag=method.delivery_tag)
        logger.info(f"Successfully processed and acknowledged event: {event_id}", event_id=event_id)
    except Exception as e:
        logger.error(f"Error processing event {event_id}: {str(e)}", event_id=event_id, error=str(e))
        
        if retry_count < RETRY_LIMIT:
            new_retry_count = retry_count + 1
            logger.warning(f"Retrying event {event_id} ({new_retry_count}/{RETRY_LIMIT})", event_id=event_id)
            
            new_headers = headers.copy()
            new_headers["x-retry-count"] = new_retry_count
            
            ch.basic_publish(
                exchange=EXCHANGE_NAME,
                routing_key=method.routing_key,
                body=body,
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    headers=new_headers
                )
            )
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            logger.error(f"Retry limit exceeded for event {event_id}. Sending to DLQ.", event_id=event_id)
            # Nack without requeue sends it to the DLX/DLQ
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def start_consumer():
    while True:
        try:
            connection = get_rabbitmq_connection()
            channel = connection.channel()

            # 1. Declare Topic Exchange
            channel.exchange_declare(
                exchange=EXCHANGE_NAME,
                exchange_type=EXCHANGE_TYPE,
                durable=True
            )

            # 2. Declare Dead Letter Exchange (DLX)
            channel.exchange_declare(
                exchange=DLX_NAME,
                exchange_type="direct",
                durable=True
            )

            # 3. Declare DLQ
            channel.queue_declare(queue=DLQ_NAME, durable=True)
            channel.queue_bind(exchange=DLX_NAME, queue=DLQ_NAME, routing_key=QUEUE_NAME)

            # 4. Declare Main Queue with DLX configuration
            channel.queue_declare(
                queue=QUEUE_NAME,
                durable=True,
                arguments={
                    "x-dead-letter-exchange": DLX_NAME,
                    "x-dead-letter-routing-key": QUEUE_NAME
                }
            )
            
            # Bind main queue to exchange with wildcard for all activity events
            channel.queue_bind(exchange=EXCHANGE_NAME, queue=QUEUE_NAME, routing_key="activity.#")

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)

            logger.info("Consumer started. Waiting for messages...")
            channel.start_consuming()
        except Exception as e:
            logger.error(f"Connection lost, retrying in 5s: {str(e)}")
            time.sleep(5)

if __name__ == "__main__":
    start_consumer()
