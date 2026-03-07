import uuid
from flask import request, jsonify
from src.services.event_producer import publish_event
from src.utils.schema_validator import ActivityEvent
from src.utils.mq_connection import check_rabbitmq_connectivity
from src.utils.logger import get_logger
from datetime import datetime
import os
from dotenv import load_dotenv
from pathlib import Path
from pydantic import ValidationError

logger = get_logger(__name__)

env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)

def create_activity_event():
    logger.info("Received request for create_activity_event")
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    # Include source_ip from request if not in data
    if "source_ip" not in data:
        data["source_ip"] = request.remote_addr

    try:
        # Pydantic validation
        event_model = ActivityEvent(**data)
        event = event_model.model_dump()
        
        # Convert UUID and datetime to strings for JSON serialization in MQ
        event["event_id"] = str(event["event_id"])
        event["timestamp"] = event["timestamp"].isoformat()
        
        # Map event_id to id for consumer consistency if needed
        event["id"] = event.pop("event_id")

        publish_event(event)

    except ValidationError as e:
        logger.warning(f"Validation error: {e.errors()}")
        return jsonify({
            "errors": [f"{err['loc']}: {err['msg']}" for err in e.errors()]
        }), 400
    except Exception as e:
        logger.error(f"Internal error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

    return jsonify({
        "message": "Event accepted for processing",
        "event_id": event["id"]
    }), 202


def health_check():
    rabbitmq_status = "UP" if check_rabbitmq_connectivity() else "DOWN"
    
    status_code = 200 if rabbitmq_status == "UP" else 500
    
    return jsonify({
        "status": "UP" if rabbitmq_status == "UP" else "DEGRADED",
        "service": "activity-event-api",
        "version": "v1",
        "environment": os.getenv("ENV", "local"),
        "checks": {
            "rabbitmq": rabbitmq_status
        }
    }), status_code