import logging
from flask import Blueprint, jsonify

from config import Config

logger = logging.getLogger("health_routes")
health_bp = Blueprint("health", __name__, url_prefix="/api/health")


@health_bp.route("", methods=["GET"])
def health_check():
    """
    GET /api/health - Diagnostic endpoint to verify backend operational readiness.
    """
    return jsonify({
        "status": "healthy",
        "service": "AI Chatbot Backend",
        "provider": Config.AI_PROVIDER,
        "primary_model": Config.AI_MODEL,
        "max_tokens": Config.GEMINI_MAX_TOKENS,
        "cors_origins": Config.CORS_ORIGINS
    }), 200
