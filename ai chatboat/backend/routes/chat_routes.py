import logging
from flask import Blueprint, request, jsonify

from config import Config
from ai_service import AIService
from chat_manager import ChatManager
from utils.validators import RequestValidator

logger = logging.getLogger("chat_routes")
chat_bp = Blueprint("chat", __name__, url_prefix="/api/chat")

# Shared instances
default_ai_service = AIService()
chat_manager = ChatManager(
    expiry_hours=Config.SESSION_EXPIRY_HOURS,
    max_history=Config.MAX_CONVERSATION_HISTORY
)


@chat_bp.route("", methods=["POST"])
def chat():
    """
    POST /api/chat - Main Chat Interaction API
    Accepts:
    {
        "message": "User input text",
        "history": [optional prior turns],
        "model": "optional model override",
        "provider": "optional provider override",
        "api_key": "optional API key override",
        "session_id": "optional session tracking ID",
        "system_instruction": "optional custom system prompt"
    }
    """
    logger.info("Received chat request: POST /api/chat")

    if not request.is_json:
        return jsonify({
            "success": False,
            "error": "Request body must be application/json"
        }), 400

    data = request.get_json(silent=True)
    is_valid, err_msg, sanitized_data = RequestValidator.validate_chat_payload(
        data,
        max_length=Config.MAX_MESSAGE_LENGTH
    )

    if not is_valid or sanitized_data is None:
        logger.warning(f"Validation failure: {err_msg}")
        return jsonify({
            "success": False,
            "error": err_msg
        }), 400

    user_message = sanitized_data["message"]
    req_history = sanitized_data["history"]
    req_model = sanitized_data["model"]
    req_provider = sanitized_data["provider"]
    req_api_key = sanitized_data["api_key"]
    req_system = sanitized_data["system_instruction"]
    session_id = data.get("session_id")

    # Manage conversation session
    session = chat_manager.get_or_create_session(
        session_id=session_id,
        system_instruction=req_system
    )
    session.add_message("user", user_message)

    # Use existing history or session history
    active_history = req_history if req_history is not None else session.get_history()[:-1]

    # Select AI Service instance
    if req_api_key or req_model or req_provider or req_system:
        active_service = AIService(
            provider=req_provider or Config.AI_PROVIDER,
            api_key=req_api_key or Config.AI_API_KEY,
            model=req_model or Config.AI_MODEL,
            system_instruction=req_system
        )
    else:
        active_service = default_ai_service

    try:
        reply_text = active_service.generate_response(
            message=user_message,
            history=active_history,
            system_instruction=req_system
        )
        session.add_message("model", reply_text)

        return jsonify({
            "success": True,
            "reply": reply_text,
            "session_id": session.session_id,
            "model": active_service.model,
            "provider": active_service.provider
        }), 200

    except ValueError as e:
        logger.warning(f"Value error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "reply": f"⚠️ **Validation Notice**: {str(e)}"
        }), 200

    except RuntimeError as e:
        logger.error(f"Runtime error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "reply": f"⚠️ **AI Service Notice**: {str(e)}"
        }), 200

    except Exception as e:
        logger.error(f"Unhandled error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "reply": f"⚠️ **System Notice**: {str(e)}"
        }), 200


@chat_bp.route("/clear", methods=["POST"])
def clear_chat():
    """
    POST /api/chat/clear - Clear chat history for a session
    """
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id")

    if session_id:
        chat_manager.delete_session(session_id)

    return jsonify({
        "success": True,
        "message": "Chat history cleared successfully."
    }), 200
