import logging
from typing import List, Dict, Any, Optional
import requests

from config import Config
from gemini_service import GeminiService
from nlp_service import NLPService

logger = logging.getLogger("ai_service")

# Optional import of official openai SDK if installed
try:
    from openai import OpenAI
    HAS_OPENAI_SDK = True
except ImportError:
    HAS_OPENAI_SDK = False


class AIService:
    """
    Unified AI Service Gateway.
    Routes requests to appropriate provider engines:
    - Google Gemini (Gemini 1.5 Flash, Gemini 2.0 Flash, Gemini 1.5 Pro)
    - OpenAI / OpenAI-compatible (Ollama, Groq, OpenRouter, LocalAI)
    - Anthropic Claude
    - Built-in resilient offline fallback
    """

    def __init__(
        self,
        provider: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        system_instruction: Optional[str] = None
    ):
        self.provider = (provider or Config.AI_PROVIDER).strip().lower()
        self.api_key = (api_key if api_key is not None else Config.AI_API_KEY).strip()
        self.model = (model or Config.AI_MODEL).strip()
        self.base_url = (base_url if base_url is not None else Config.AI_BASE_URL).strip()
        self.system_instruction = system_instruction or "You are a helpful, intelligent, and friendly AI assistant."

        self.gemini_service = None
        self.openai_client = None

        self._init_clients()

    @staticmethod
    def is_valid_key(key: Optional[str]) -> bool:
        """Check if an API key is a non-empty, non-placeholder token."""
        if not key or not isinstance(key, str):
            return False
        k = key.strip().lower()
        if not k or k in ("", "none", "null", "undefined", "sk-...", "your_gemini_api_key_here", "your_api_key_here"):
            return False
        if "your_" in k or "your-" in k or "api_key_here" in k or "change_me" in k:
            return False
        return True

    def _init_clients(self):
        """Initialize provider SDK clients."""
        has_key = self.is_valid_key(self.api_key)

        # Initialize Gemini Service if provider is gemini or model starts with gemini
        if self.provider == "gemini" or self.model.startswith("gemini"):
            self.gemini_service = GeminiService(
                api_key=self.api_key if has_key else None,
                model=self.model,
                system_instruction=self.system_instruction
            )

        # Initialize OpenAI SDK client
        if HAS_OPENAI_SDK and self.provider in ("openai", "ollama", "custom"):
            try:
                client_kwargs = {}
                if has_key:
                    client_kwargs["api_key"] = self.api_key
                elif self.provider == "ollama":
                    client_kwargs["api_key"] = "ollama"

                if self.base_url:
                    client_kwargs["base_url"] = self.base_url
                elif self.provider == "ollama":
                    client_kwargs["base_url"] = "http://localhost:11434/v1"

                if "api_key" in client_kwargs:
                    self.openai_client = OpenAI(**client_kwargs)
                    logger.info(f"Initialized OpenAI SDK client with model '{self.model}'")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI SDK client: {e}")
                self.openai_client = None

    def generate_response(
        self,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None,
        system_instruction: Optional[str] = None
    ) -> str:
        """
        Main response generation pipeline with intent detection & provider dispatch.

        :param message: The user prompt
        :param history: Optional past messages list
        :param system_instruction: Optional override for system prompt
        :return: Generated text reply
        """
        if not message or not isinstance(message, str) or not message.strip():
            raise ValueError("Message is required and cannot be empty.")

        clean_prompt = message.strip()
        base_system = system_instruction or self.system_instruction

        # NLP Intent Detection & Prompt Enhancement
        intent = NLPService.detect_intent(clean_prompt)
        enhanced_prompt = NLPService.enhance_system_prompt(base_system, intent)

        has_key = self.is_valid_key(self.api_key)

        # 1. Google Gemini Provider
        if self.provider == "gemini" or self.model.startswith("gemini"):
            if has_key:
                if not self.gemini_service:
                    self.gemini_service = GeminiService(
                        api_key=self.api_key,
                        model=self.model,
                        system_instruction=enhanced_prompt
                    )
                return self.gemini_service.generate_response(
                    message=clean_prompt,
                    history=history,
                    system_prompt=enhanced_prompt
                )
            return self._generate_offline_fallback(clean_prompt, intent)

        # 2. Anthropic Claude Provider
        if self.provider == "anthropic":
            if has_key:
                return self._call_anthropic_api(clean_prompt, history, enhanced_prompt)
            return self._generate_offline_fallback(clean_prompt, intent)

        # 3. OpenAI / Ollama / Custom Provider
        if self.provider in ("openai", "ollama", "custom"):
            if has_key or self.base_url or self.provider == "ollama":
                return self._call_openai_compatible_api(clean_prompt, history, enhanced_prompt)

        # 4. Offline Fallback Responder
        return self._generate_offline_fallback(clean_prompt, intent)

    def _call_openai_compatible_api(
        self,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """Execute OpenAI-compatible /chat/completions request."""
        messages = self._format_messages_for_openai(message, history, system_prompt)

        # Try official OpenAI SDK first
        if self.openai_client:
            try:
                response = self.openai_client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7
                )
                reply = response.choices[0].message.content
                if reply:
                    return reply.strip()
            except Exception as e:
                logger.warning(f"OpenAI SDK error: {e}. Falling back to REST.")

        # Direct HTTP REST fallback
        endpoint = self.base_url.rstrip("/") + "/chat/completions" if self.base_url else "https://api.openai.com/v1/chat/completions"
        if self.provider == "ollama" and not self.base_url:
            endpoint = "http://localhost:11434/v1/chat/completions"

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key or 'ollama'}"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7
        }

        try:
            resp = requests.post(endpoint, json=payload, headers=headers, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"].strip()
            else:
                err_msg = f"HTTP {resp.status_code}"
                try:
                    err_json = resp.json()
                    if "error" in err_json:
                        err_msg = err_json["error"].get("message", str(err_json["error"]))
                except Exception:
                    pass
                raise RuntimeError(f"OpenAI Provider Error: {err_msg}")
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Connection error to AI provider: {str(e)}")

    def _call_anthropic_api(
        self,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """Execute Anthropic Claude messages request."""
        endpoint = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        messages = []
        if history:
            for item in history:
                role = "user" if item.get("role") in ["user", "human"] else "assistant"
                content = item.get("content") or item.get("text") or ""
                if isinstance(content, list):
                    content = " ".join(str(p) for p in content)
                if content:
                    messages.append({"role": role, "content": str(content)})

        messages.append({"role": "user", "content": message.strip()})

        payload = {
            "model": self.model or "claude-3-5-sonnet-20241022",
            "max_tokens": 4096,
            "messages": messages
        }
        if system_prompt:
            payload["system"] = system_prompt.strip()

        try:
            resp = requests.post(endpoint, json=payload, headers=headers, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                return data["content"][0]["text"].strip()
            else:
                raise RuntimeError(f"Anthropic API returned HTTP {resp.status_code}: {resp.text}")
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Connection error to Anthropic API: {str(e)}")

    def _format_messages_for_openai(
        self,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None,
        system_prompt: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """Format history list into standard OpenAI message dictionaries."""
        messages = [
            {
                "role": "system",
                "content": (system_prompt or self.system_instruction).strip()
            }
        ]

        if history:
            for item in history:
                role = "user" if item.get("role") in ["user", "human"] else "assistant"
                content = item.get("content") or item.get("text") or ""
                if isinstance(content, list):
                    content = " ".join(str(c) for c in content)
                if content:
                    messages.append({"role": role, "content": str(content)})

        messages.append({"role": "user", "content": message.strip()})
        return messages

    def _generate_offline_fallback(self, message: str, intent: str = "general") -> str:
        """Provide intelligent built-in fallback response when running without an API key."""
        msg_lower = message.strip().lower()

        if intent == "greeting" or any(g in msg_lower for g in ["hello", "hi", "hey"]):
            return (
                "👋 **Hello! I am your AI Chatbot assistant.**\n\n"
                "I am running locally and ready to help! You can connect me to live **Google Gemini Flash** "
                "or other LLM models anytime by adding your API key in `.env` or in the settings modal."
            )

        if "python" in msg_lower:
            return (
                "### 🐍 Python Programming\n"
                "Python is a versatile, high-level programming language renowned for its readable syntax and vast library ecosystem. "
                "It is the industry standard for AI, machine learning, data science, automation, and web development (Flask/Django)."
            )

        if "flask" in msg_lower:
            return (
                "### 🌶️ Flask Web Framework\n"
                "Flask is a lightweight Python WSGI web application framework. It provides flexible routing, modular blueprints, "
                "and straightforward REST API development."
            )

        if intent == "coding":
            return (
                f"### 💻 Code Analysis for: *\"{message}\"*\n\n"
                "```python\n"
                "# Example solution template\n"
                "def solve_task(data):\n"
                "    \"\"\"Process and return result.\"\"\"\n"
                "    return {'status': 'success', 'data': data}\n"
                "```\n\n"
                "💡 *Connect your Gemini API key in `.env` or settings to generate dynamic code solutions!*"
            )

        return (
            f"You asked: *\"{message}\"*\n\n"
            "💡 **Backend Status**: The Flask server and NLP engine are working properly! "
            "To unlock full cloud AI capabilities, configure your `GEMINI_API_KEY` in `backend/.env` or enter it in the UI settings."
        )