import os
from uuid import UUID

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from postgrest import APIError
from supabase import Client, create_client

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

supabase_url = os.environ.get("SUPABASE_URL")
supabase_key = os.environ.get("SUPABASE_PUBLISHABLE_KEY")
if not supabase_url or not supabase_key:
    raise RuntimeError(
        "Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY environment variables."
    )

app = Flask(__name__)

supabase: Client = create_client(
    supabase_url,
    supabase_key,
)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


def _parse_uuid(value):
    try:
        return str(UUID(value))
    except (AttributeError, TypeError, ValueError):
        return None


def _database_error(error):
    return jsonify({"error": "Database request failed", "details": error.message}), 500


@app.route("/")
def index():
    return jsonify({"message": "CampusConnect API is running"})


@app.route("/api/events", methods=["GET"])
def list_events():
    try:
        response = supabase.table("events").select("*").execute()
    except APIError as error:
        return _database_error(error)

    return jsonify(response.data)


@app.route("/api/events/<event_id>", methods=["GET"])
def get_event(event_id):
    event_id = _parse_uuid(event_id)
    if event_id is None:
        return jsonify({"error": "event_id must be a valid UUID"}), 400

    try:
        response = (
            supabase.table("events")
            .select("*")
            .eq("id", event_id)
            .limit(1)
            .execute()
        )
    except APIError as error:
        return _database_error(error)

    if not response.data:
        return jsonify({"error": "Event not found"}), 404

    return jsonify(response.data[0])


@app.route("/api/registrations", methods=["POST"])
def create_registration():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    user_id = _parse_uuid(payload.get("user_id"))
    event_id = _parse_uuid(payload.get("event_id"))
    if user_id is None or event_id is None:
        return jsonify({"error": "user_id and event_id must be valid UUIDs"}), 400

    try:
        event_response = (
            supabase.table("events")
            .select("id,capacity")
            .eq("id", event_id)
            .limit(1)
            .execute()
        )
        if not event_response.data:
            return jsonify({"error": "Event not found"}), 404

        duplicate_response = (
            supabase.table("registrations")
            .select("id")
            .eq("user_id", user_id)
            .eq("event_id", event_id)
            .limit(1)
            .execute()
        )
        if duplicate_response.data:
            return jsonify({"error": "User is already registered for this event"}), 409

        event = event_response.data[0]
        count_response = (
            supabase.table("registrations")
            .select("id", count="exact", head=True)
            .eq("event_id", event_id)
            .execute()
        )
        if count_response.count is None:
            return jsonify({"error": "Could not determine event registration count"}), 500
        if event["capacity"] is not None and count_response.count >= event["capacity"]:
            return jsonify({"error": "Event capacity has been reached"}), 409

        registration_response = (
            supabase.table("registrations")
            .insert({"user_id": user_id, "event_id": event_id})
            .select("*")
            .execute()
        )
    except APIError as error:
        if getattr(error, "code", None) == "23505":
            return jsonify({"error": "User is already registered for this event"}), 409
        return _database_error(error)

    return jsonify(registration_response.data[0]), 201


@app.route("/api/me/registrations", methods=["GET"])
def list_user_registrations():
    user_id = _parse_uuid(request.args.get("user_id"))
    if user_id is None:
        return jsonify({"error": "user_id query parameter must be a valid UUID"}), 400

    try:
        response = (
            supabase.table("registrations")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )
    except APIError as error:
        return _database_error(error)

    return jsonify(response.data)


@app.route("/api/events/<event_id>/registrations", methods=["GET"])
def list_event_registrations(event_id):
    event_id = _parse_uuid(event_id)
    if event_id is None:
        return jsonify({"error": "event_id must be a valid UUID"}), 400

    try:
        event_response = (
            supabase.table("events")
            .select("id")
            .eq("id", event_id)
            .limit(1)
            .execute()
        )
        if not event_response.data:
            return jsonify({"error": "Event not found"}), 404

        response = (
            supabase.table("registrations")
            .select("*")
            .eq("event_id", event_id)
            .execute()
        )
    except APIError as error:
        return _database_error(error)

    return jsonify(response.data)


if __name__ == "__main__":
    app.run(debug=True)