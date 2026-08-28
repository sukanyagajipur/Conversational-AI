from typing import Dict, Any, Tuple, Optional, List


class RequestValidator:
    """Validator class for sanitizing and validating incoming API request payloads."""

    @staticmethod
    def validate_chat_payload(
        data: Optional[Dict[str, Any]],
        max_length: int = 10000
    ) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """
        Validate POST /api/chat payload.

        :param data: Parsed JSON payload
        :param max_length: Maximum allowed character length for message
        :return: (is_valid, error_message, sanitized_data)
        """
        if data is None or not isinstance(data, dict):
            return False, "Request body must be a valid JSON object.", None

        # Accept either 'message' or 'prompt'
        raw_message = data.get("message")
        if raw_message is None:
            raw_message = data.get("prompt")

        if raw_message is None or not isinstance(raw_message, str) or not raw_message.strip():
            return False, "Message is required and cannot be empty.", None

        clean_message = raw_message.strip()

        if len(clean_message) > max_length:
            return False, f"Message length exceeds maximum limit of {max_length} characters.", None

        # Validate history array if supplied
        raw_history = data.get("history")
        clean_history: Optional[List[Dict[str, Any]]] = None

        if raw_history is not None:
            if not isinstance(raw_history, list):
                return False, "History must be an array of past message objects.", None

            clean_history = []
            for item in raw_history:
                if isinstance(item, dict):
                    role = item.get("role", "user")
                    content = item.get("content") or item.get("text") or ""
                    if isinstance(content, list):
                        content = " ".join(str(p) for p in content)
                    clean_history.append({
                        "role": "user" if role in ("user", "human") else "model",
                        "content": str(content)
                    })

        sanitized_data = {
            "message": clean_message,
            "history": clean_history,
            "provider": data.get("provider"),
            "model": data.get("model"),
            "api_key": data.get("api_key"),
            "system_instruction": data.get("system_instruction")
        }

        return True, None, sanitized_data
