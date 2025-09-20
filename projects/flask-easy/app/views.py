from flask import Blueprint, request, jsonify
from app import db
from app.models import Event
from datetime import datetime, timezone
from .log_processor import process_log_entry
from .metrics import Metrics

# ------------------ Metrics / Logs ------------------
metrics = Metrics()
logs_blueprint = Blueprint("logs", __name__)
logs = []  # in-memory logs


@logs_blueprint.route("/logs", methods=["POST"])
def add_log():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON data"}), 400

    required_fields = ["timestamp", "level", "message"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Invalid log data: Missing field: {field}"}), 400

    timestamp = data["timestamp"]
    level = data["level"]
    message = data["message"]

    if not isinstance(timestamp, str) or not isinstance(level, str) or not isinstance(message, str):
        return jsonify({"error": "Fields timestamp, level, and message must be strings"}), 400

    valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
    if level.upper() not in valid_levels:
        return jsonify({"error": f"Invalid level: {level}"}), 400

    log_entry = {"timestamp": timestamp, "level": level.upper(), "message": message}
    process_log_entry(log_entry)
    logs.append(log_entry)
    metrics.increment_logs_processed()

    return jsonify({"status": "Log entry processed successfully"}), 201


@logs_blueprint.route("/logs", methods=["GET"])
def get_logs():
    level_filter = request.args.get("level")
    sort_order = request.args.get("sort", "asc").lower()

    filtered_logs = logs
    if level_filter:
        filtered_logs = [log for log in logs if log["level"] == level_filter.upper()]

    try:
        filtered_logs.sort(key=lambda x: x["timestamp"], reverse=(sort_order == "desc"))
    except Exception:
        pass

    return jsonify(filtered_logs), 200


@logs_blueprint.route("/metrics", methods=["GET"])
def get_metrics():
    return jsonify(
        logs_processed=metrics.logs_processed,
        notifications_sent=metrics.notifications_sent,
    ), 200


# ------------------ Events ------------------
events_blueprint = Blueprint("events", __name__)
DATE_FORMAT = "%d-%m-%Y"


def parse_date(date_str):
    try:
        return datetime.strptime(date_str, DATE_FORMAT).date()
    except Exception:
        return None


@events_blueprint.route("", methods=["POST"])
def create_event():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid request body"}), 400

    name = data.get("name")
    date_str = data.get("date")
    venue = data.get("venue")
    available_tickets = data.get("available_tickets")
    price = data.get("price")

    if not all([name, date_str, venue, available_tickets, price]):
        return jsonify({"error": "Invalid request body"}), 400

    date = parse_date(date_str)
    if not date:
        return jsonify({"error": "Invalid date format. Use dd-mm-yyyy"}), 400

    event = Event(
        name=name,
        date=date,
        venue=venue,
        available_tickets=available_tickets,
        price=price,
    )
    db.session.add(event)
    db.session.commit()

    return jsonify(
        {
            "id": event.id,
            "name": event.name,
            "date": event.date.strftime(DATE_FORMAT),
            "venue": event.venue,
            "available_tickets": event.available_tickets,
            "price": event.price,
        }
    ), 201


@events_blueprint.route("", methods=["GET"])
def get_all_events():
    events = Event.query.order_by(Event.date).all()
    return (
        jsonify(
            [
                {
                    "id": e.id,
                    "name": e.name,
                    "date": e.date.strftime(DATE_FORMAT),
                    "venue": e.venue,
                    "available_tickets": e.available_tickets,
                    "price": e.price,
                }
                for e in events
            ]
        ),
        200,
    )


@events_blueprint.route("/<int:event_id>", methods=["GET"])
def get_event_by_id(event_id):
    event = db.session.get(Event, event_id)  # ✅ SQLAlchemy 2.x style
    if not event:
        return jsonify({"error": "Event not found"}), 404
    return jsonify(
        {
            "id": event.id,
            "name": event.name,
            "date": event.date.strftime(DATE_FORMAT),
            "venue": event.venue,
            "available_tickets": event.available_tickets,
            "price": event.price,
        }
    )


@events_blueprint.route("/purchase", methods=["POST"])
def purchase_tickets():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid request body"}), 400

    event_id = data.get("event_id")
    quantity = data.get("quantity")

    if not event_id or not quantity:
        return jsonify({"error": "Invalid request body"}), 400

    event = db.session.get(Event, event_id)  # ✅ SQLAlchemy 2.x style
    if not event:
        return jsonify({"error": "Event not found"}), 404

    if event.available_tickets < quantity:
        return jsonify({"error": "Not enough tickets available"}), 400

    event.available_tickets -= quantity
    db.session.commit()

    total_amount = quantity * event.price
    return (
        jsonify(
            {
                "message": "Purchase successful",              # ✅ match test
                "total_amount": total_amount,
                "available_tickets": event.available_tickets,  # ✅ match test
            }
        ),
        201,
    )


@events_blueprint.route("/upcoming", methods=["GET"])
def get_upcoming_events():
    start_date_str = request.args.get("startDate")
    end_date_str = request.args.get("endDate")

    today = datetime.now(timezone.utc).date()  # ✅ proper date object
    start_date = today

    if start_date_str:
        start_date = parse_date(start_date_str)
        if not start_date:
            return jsonify({"error": "Invalid date format. Use dd-mm-yyyy"}), 400

    end_date = None
    if end_date_str:
        end_date = parse_date(end_date_str)
        if not end_date:
            return jsonify({"error": "Invalid date format. Use dd-mm-yyyy"}), 400

    if end_date and start_date > end_date:
        return jsonify({"error": "Start date cannot be after end date"}), 400

    query = Event.query.filter(Event.date >= start_date)
    if end_date:
        query = query.filter(Event.date <= end_date)

    events = query.order_by(Event.date).all()
    return (
        jsonify(
            [
                {
                    "id": e.id,
                    "name": e.name,
                    "date": e.date.strftime(DATE_FORMAT),
                    "venue": e.venue,
                    "available_tickets": e.available_tickets,
                    "price": e.price,
                }
                for e in events
            ]
        ),
        200,
    )



@events_blueprint.route("/<int:event_id>", methods=["DELETE"])
def delete_event(event_id):
    event = db.session.get(Event, event_id)  # ✅ SQLAlchemy 2.x style
    if not event:
        return jsonify({"error": "Event not found"}), 404

    db.session.delete(event)
    db.session.commit()
    return jsonify({"message": "Event deleted"}), 200
