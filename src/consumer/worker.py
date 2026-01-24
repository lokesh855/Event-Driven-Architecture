import json
from src.utils.mq_connection import get_rabbitmq_connection
from src.services.data_service import save_activity_event

QUEUE_NAME = "activity_events"

def callback(ch, method, properties, body):
    event = json.loads(body)
    save_activity_event(event)
    ch.basic_ack(delivery_tag=method.delivery_tag)

def start_consumer():
    connection = get_rabbitmq_connection()
    channel = connection.channel()

    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)

    print("Consumer started. Waiting for messages...")
    channel.start_consuming()

if __name__ == "__main__":
    start_consumer()
