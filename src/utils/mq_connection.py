import pika
import os
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)

def get_rabbitmq_connection():
    credentials = pika.PlainCredentials(
        os.getenv("RABBITMQ_USER"),
        os.getenv("RABBITMQ_PASS")
    )
    parameters = pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "localhost"),
        port=int(os.getenv("RABBITMQ_PORT", 5672)),
        credentials=credentials,
        connection_attempts=3,
        retry_delay=5
    )

    return pika.BlockingConnection(parameters)

def check_rabbitmq_connectivity():
    try:
        connection = get_rabbitmq_connection()
        if connection.is_open:
            connection.close()
            return True
        return False
    except Exception:
        return False

