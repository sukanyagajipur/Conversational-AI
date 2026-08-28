import os
from flask import Blueprint, send_from_directory

static_bp = Blueprint("static_routes", __name__)

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))


@static_bp.route("/")
def index():
    """Serve the frontend index.html."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@static_bp.route("/<path:path>")
def serve_static(path):
    """Serve frontend static files (CSS, JS, assets)."""
    return send_from_directory(FRONTEND_DIR, path)
