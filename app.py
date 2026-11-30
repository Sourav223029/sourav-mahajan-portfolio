"""Flask application and MongoDB integration for Sourav Mahajan's portfolio."""

from datetime import datetime, timezone
import os
import re
from typing import Any

import certifi
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from data.resume_data import RESUME_DATA
from utils.validators import validate_contact_payload

load_dotenv()

_mongo_client: MongoClient | None = None


def get_database():
    """Return the configured MongoDB database instance, or None if unavailable."""
    global _mongo_client

    mongo_uri = os.getenv("MONGO_URI", "").strip()
    if not mongo_uri:
        return None

    db_name = os.getenv("MONGO_DB_NAME", "portfolio_db").strip() or "portfolio_db"

    try:
        if _mongo_client is None:
            _mongo_client = MongoClient(
                mongo_uri,
                tlsCAFile=certifi.where(),
                serverSelectionTimeoutMS=5000,
            )
        return _mongo_client[db_name]
    except PyMongoError:
        return None


def seed_projects_if_empty(db) -> list[dict[str, Any]]:
    """Load projects from MongoDB, seeding resume defaults on first connection."""
    collection = db["projects"]
    existing = list(collection.find({}, {"_id": 0}).sort("order", 1))
    if existing:
        return existing

    defaults = [dict(project) for project in RESUME_DATA["projects"]]
    collection.insert_many(defaults)
    return list(collection.find({}, {"_id": 0}).sort("order", 1))


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)

    @app.get("/")
    def home():
        return render_template("index.html", data=RESUME_DATA)

    @app.get("/api/health")
    def health_check():
        db = get_database()
        if db is None:
            return jsonify(
                {
                    "status": "ok",
                    "mongodb": "not_configured",
                    "message": "Set MONGO_URI in .env or Render Environment Variables.",
                }
            )

        try:
            db.command("ping")
            return jsonify({"status": "ok", "mongodb": "connected", "database": db.name})
        except PyMongoError as exc:
            return (
                jsonify(
                    {
                        "status": "degraded",
                        "mongodb": "error",
                        "message": f"MongoDB connection failed: {exc}",
                    }
                ),
                503,
            )

    @app.get("/api/projects")
    def list_projects():
        db = get_database()
        if db is None:
            return jsonify({"source": "static", "projects": RESUME_DATA["projects"]})

        try:
            projects = seed_projects_if_empty(db)
            return jsonify({"source": "mongodb", "projects": projects})
        except PyMongoError:
            return jsonify({"source": "static_fallback", "projects": RESUME_DATA["projects"]})

    @app.post("/api/projects")
    def add_project():
        admin_key = os.getenv("ADMIN_KEY", "").strip()
        provided_key = request.headers.get("X-Admin-Key", "").strip()
        if not admin_key or provided_key != admin_key:
            return jsonify({"error": "Unauthorized. Valid X-Admin-Key header required."}), 401

        db = get_database()
        if db is None:
            return jsonify({"error": "MongoDB is not configured."}), 503

        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", "")).strip()
        period = str(payload.get("period", "")).strip()
        summary = str(payload.get("summary", "")).strip()
        tools = payload.get("tools", [])
        bullets = payload.get("bullets", [])

        if not title or not summary or not isinstance(tools, list) or not isinstance(bullets, list):
            return jsonify({"error": "Provide title, summary, tools (list), and bullets (list)."}), 400

        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        doc = {
            "slug": slug,
            "title": title,
            "period": period or "Recent",
            "tools": [str(t).strip() for t in tools if str(t).strip()],
            "metric": str(payload.get("metric", "Analytics Project")).strip(),
            "summary": summary,
            "bullets": [str(b).strip() for b in bullets if str(b).strip()],
            "order": int(payload.get("order", 99)),
        }

        try:
            db["projects"].update_one({"slug": slug}, {"$set": doc}, upsert=True)
            return jsonify({"message": "Project saved to MongoDB.", "project": doc}), 201
        except PyMongoError as exc:
            return jsonify({"error": f"Database error: {exc}"}), 500

    @app.post("/api/contact")
    def submit_contact():
        is_valid, result = validate_contact_payload(request.get_json(silent=True))
        if not is_valid:
            return jsonify({"error": result}), 400

        db = get_database()
        if db is None:
            return (
                jsonify(
                    {
                        "error": (
                            "MongoDB is not connected yet. Configure MONGO_URI in .env "
                            "or Render Environment Variables, or email souravjiimahajan332@gmail.com directly."
                        )
                    }
                ),
                503,
            )

        document = {
            **result,
            "created_at": datetime.now(timezone.utc),
            "source": "portfolio_contact_form",
        }

        try:
            insert_result = db["messages"].insert_one(document)
            return (
                jsonify(
                    {
                        "message": "Thanks for reaching out! Your message was saved to MongoDB.",
                        "id": str(insert_result.inserted_id),
                    }
                ),
                201,
            )
        except PyMongoError as exc:
            return jsonify({"error": f"Failed to save message: {exc}"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
