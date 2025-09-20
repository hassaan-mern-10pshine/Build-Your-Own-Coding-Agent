from flask import Blueprint, jsonify, request
from app.log_processor import log_processor

# Create a blueprint for log-related routes
logs_blueprint = Blueprint("logs", __name__)

# --------------------------
# Root route (for /)
# --------------------------
@logs_blueprint.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Flask-Hard Project Running!"}), 200

# --------------------------
# Metrics route
# --------------------------
@logs_blueprint.route("/metrics", methods=["GET"])
def get_metrics():
    return jsonify(log_processor.get_metrics()), 200

# --------------------------
# Add a log (POST /logs)
# --------------------------
@logs_blueprint.route("/logs", methods=["POST"])
def add_log():
    data = request.json
    if not data or "message" not in data or "level" not in data:
        return jsonify({"error": "Invalid log data"}), 400
    log_processor.enqueue_log(data)
    return jsonify({"status": "Log processed successfully"}), 201

# --------------------------
# Get logs (GET /logs)
# --------------------------
@logs_blueprint.route("/logs", methods=["GET"])
def get_logs():
    level = request.args.get("level")
    if level:
        level = level.upper()
        logs = log_processor.get_logs(level) if level in log_processor.logs_store else []
    else:
        logs = log_processor.get_logs()
    return jsonify(logs), 200
