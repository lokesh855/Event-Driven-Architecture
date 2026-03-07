import mysql.connector
import os
from dotenv import load_dotenv
from pathlib import Path
import json
from datetime import datetime


# Load .env safely
env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )


def save_activity_event(event: dict):
    conn = get_db_connection()
    cursor = conn.cursor()

    raw_ts = event["timestamp"]
    parsed_ts = datetime.fromisoformat(
        raw_ts.replace("Z", "+00:00")
    )
    mysql_ts = parsed_ts.strftime("%Y-%m-%d %H:%M:%S")
    processed_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    query = """
    INSERT IGNORE INTO activity_logs
    (id, user_id, event_type, timestamp, source_ip, payload, processed_at)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    cursor.execute(query, (
        event["id"],
        event["user_id"],
        event["event_type"],
        mysql_ts,                     
        event.get("source_ip"),
        json.dumps(event.get("payload")),
        processed_at
    ))

    conn.commit()
    cursor.close()
    conn.close()
