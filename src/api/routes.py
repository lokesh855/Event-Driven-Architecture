from flask import Blueprint
from src.api.controllers import create_activity_event, health_check

api_routes = Blueprint("api_routes", __name__)

api_routes.add_url_rule(
    "/api/v1/activity-events",
    view_func=create_activity_event,
    methods=["POST"]
)

api_routes.add_url_rule(
    "/health",
    view_func=health_check,
    methods=["GET"]
)