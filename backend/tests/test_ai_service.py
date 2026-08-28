import os
import sys
import pytest

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ai_service import AIService
from gemini_service import GeminiService


def test_ai_service_initialization():
    """Test default initialization and key validation."""
    service = AIService()
    assert service.provider is not None
    assert service.model is not None


def test_is_valid_key():
    """Test filtering of placeholder and blank API keys."""
    assert not AIService.is_valid_key("")
    assert not AIService.is_valid_key(None)
    assert not AIService.is_valid_key("your_gemini_api_key_here")
    assert not AIService.is_valid_key("YOUR_API_KEY_HERE")
    assert not AIService.is_valid_key("sk-...")
    assert AIService.is_valid_key("AIzaSyB1234567890abcdef")


def test_offline_fallback_response():
    """Test that empty keys gracefully trigger offline responder without crashing."""
    service = AIService(provider="gemini", api_key="", model="gemini-1.5-flash")
    reply = service.generate_response("Hello!")
    assert "Hello" in reply or "AI Chatbot" in reply


def test_empty_message_validation():
    """Test that empty or whitespace-only messages raise ValueError."""
    service = AIService()
    with pytest.raises(ValueError):
        service.generate_response("")
    with pytest.raises(ValueError):
        service.generate_response("   ")


def test_gemini_service_fallback_model_list():
    """Test Gemini Service models fallback resolution."""
    service = GeminiService(api_key="", model="gemini-1.5-flash")
    assert service.model == "gemini-1.5-flash"
