import uuid
from flask import request, jsonify
from src.services.event_producer import publish_event
from datetime import datetime
import os
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)

def create_activity_event():
    data = request.get_json()

    errors = []

    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    if not isinstance(data.get("event_id"), str):
        errors.append("event_id must be a valid string")

    if not data.get("user_id"):
        errors.append("user_id is required")

    if not isinstance(data.get("event_type"), str):
        errors.append("event_type must be a string")

    try:
        datetime.fromisoformat(data.get("timestamp"))
    except Exception:
        errors.append("timestamp must be valid ISO 8601")

    if errors:
        return jsonify({"errors": errors}), 400

    event = {
        "id": data["event_id"],
        "user_id": data["user_id"],
        "event_type": data["event_type"],
        "timestamp": data["timestamp"],
        "source_ip": request.remote_addr,
        "payload": data.get("payload", {})
    }

    try:
        publish_event(event)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({
        "message": "Event accepted for processing",
        "event_id": event["id"]
    }), 202


def health_check():
    return jsonify({
        "status": "UP",
        "service": "activity-event-api",
        "version": "v1",
        "environment": os.getenv("ENV", "local")
    }), 200