import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Central configuration class loaded from environment variables with safe defaults."""

    # AI Provider & Model Configuration
    # Supported providers: "gemini", "openai", "anthropic", "ollama", "custom"
    AI_PROVIDER = os.getenv(
        "AI_PROVIDER",
        "gemini" if os.getenv("GEMINI_API_KEY") else os.getenv("DEFAULT_AI_PROVIDER", "gemini")
    ).strip().lower()

    # Model configuration (Defaults to primary Gemini Flash model)
    AI_MODEL = os.getenv(
        "AI_MODEL",
        os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    ).strip()

    AI_API_KEY = os.getenv(
        "AI_API_KEY",
        os.getenv("GEMINI_API_KEY", os.getenv("OPENAI_API_KEY", os.getenv("ANTHROPIC_API_KEY", "")))
    ).strip()

    AI_BASE_URL = os.getenv("AI_BASE_URL", "").strip()

    # Google Gemini Specific Configurations
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", os.getenv("AI_API_KEY", "")).strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", os.getenv("AI_MODEL", "gemini-1.5-flash")).strip()
    GEMINI_FALLBACK_MODELS = [
        m.strip() for m in os.getenv("GEMINI_FALLBACK_MODELS", "gemini-2.0-flash,gemini-1.5-pro").split(",") if m.strip()
    ]

    # Hyperparameters
    GEMINI_MAX_TOKENS = int(os.getenv("GEMINI_MAX_TOKENS", os.getenv("MAX_OUTPUT_TOKENS", 4096)))
    GEMINI_TEMPERATURE = float(os.getenv("GEMINI_TEMPERATURE", os.getenv("TEMPERATURE", 0.7)))
    GEMINI_TOP_P = float(os.getenv("GEMINI_TOP_P", os.getenv("TOP_P", 0.95)))
    GEMINI_TOP_K = int(os.getenv("GEMINI_TOP_K", os.getenv("TOP_K", 40)))

    # Conversation Memory Limits
    MAX_CONVERSATION_HISTORY = int(os.getenv("MAX_CONVERSATION_HISTORY", os.getenv("MAX_HISTORY_TURNS", 20)))
    SESSION_EXPIRY_HOURS = int(os.getenv("SESSION_EXPIRY_HOURS", 24))

    # Flask Server Settings
    PORT = int(os.getenv("PORT", 5000))
    HOST = os.getenv("HOST", "0.0.0.0")
    DEBUG = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1", "t")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-gemini-ai-chatbot-secret-key-change-in-production")

    # Security & Input Limits
    MAX_MESSAGE_LENGTH = int(os.getenv("MAX_MESSAGE_LENGTH", 10000))

    # CORS Allowed Origins
    _raw_cors = os.getenv("CORS_ORIGINS", "")
    if _raw_cors and _raw_cors.strip() != "*":
        CORS_ORIGINS: List[str] = [origin.strip() for origin in _raw_cors.split(",") if origin.strip()]
    else:
        CORS_ORIGINS = [
            "http://localhost:5000",
            "http://127.0.0.1:5000",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:5500",
            "http://127.0.0.1:5500",
            "http://localhost:8080",
            "http://127.0.0.1:8080"
        ]