import os
import sys
from flask import Flask, jsonify
from flask_cors import CORS

# Ensure backend directory is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from config import Config
from utils.logger import setup_logger
from routes.chat_routes import chat_bp
from routes.health_routes import health_bp
from routes.static_routes import static_bp

logger = setup_logger("app")


def create_app() -> Flask:
    """
    Application factory pattern for AI Chatbot Flask backend.
    Initializes configuration, registers blueprints, CORS, and error handlers.
    """
    frontend_dir = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))
    app = Flask(__name__, static_folder=frontend_dir, static_url_path="")
    app.config["SECRET_KEY"] = Config.SECRET_KEY

    # Configure CORS
    CORS(
        app,
        resources={r"/api/*": {"origins": Config.CORS_ORIGINS}},
        supports_credentials=True,
        methods=["GET", "POST", "OPTIONS"]
    )

    # Register Blueprints
    app.register_blueprint(static_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(health_bp)

    # Global Error Handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "success": False,
            "error": "The requested resource was not found."
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "success": False,
            "error": "HTTP method not allowed for this endpoint."
        }), 405

    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {error}")
        return jsonify({
            "success": False,
            "error": "Internal server error occurred."
        }), 500

    return app


# Instantiate app for WSGI / direct runner
app = create_app()

if __name__ == "__main__":
    logger.info(f"Starting AI Chatbot server on port {Config.PORT} (Debug={Config.DEBUG})...")
    logger.info(f"Primary AI Provider: {Config.AI_PROVIDER.upper()}, Model: {Config.AI_MODEL}")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )