import logging
from typing import List, Dict, Any, Optional
import requests

from config import Config

logger = logging.getLogger("gemini_service")

import warnings

# Try importing official modern google-genai SDK
try:
    from google import genai
    from google.genai import types as genai_types
    HAS_GOOGLE_GENAI = True
except ImportError:
    HAS_GOOGLE_GENAI = False

# Try importing legacy google.generativeai SDK
try:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=FutureWarning)
        import google.generativeai as legacy_genai
    HAS_LEGACY_GENAI = True
except ImportError:
    HAS_LEGACY_GENAI = False


class GeminiService:
    """
    Dedicated Google Gemini service class.
    Provides complete support for:
    - Official Google GenAI SDK (Client)
    - Legacy google.generativeai SDK (GenerativeModel)
    - Direct HTTP REST Google Generative Language API (zero external SDK dependencies)
    - Multimodal support, hyperparameters, and model fallbacks.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        system_instruction: Optional[str] = None
    ):
        self.api_key = (api_key if api_key is not None else Config.GEMINI_API_KEY).strip()
        self.model = (model or Config.GEMINI_MODEL).strip()
        self.system_instruction = system_instruction or "You are a helpful, intelligent, and friendly AI assistant."
        self.client = None

        if self.is_valid_key(self.api_key):
            self._init_client()

    @staticmethod
    def is_valid_key(key: Optional[str]) -> bool:
        """Check if the provided API key is a valid non-placeholder token."""
        if not key or not isinstance(key, str):
            return False
        k = key.strip().lower()
        if not k or k in ("", "none", "null", "undefined", "your_gemini_api_key_here"):
            return False
        if "your_" in k or "your-" in k or "api_key_here" in k or "change_me" in k:
            return False
        return True

    def _init_client(self):
        """Initialize Google GenAI SDK client if available."""
        if not self.is_valid_key(self.api_key):
            return

        if HAS_GOOGLE_GENAI:
            try:
                self.client = genai.Client(api_key=self.api_key)
                logger.info(f"Initialized official Google GenAI client with model: {self.model}")
            except Exception as e:
                logger.warning(f"Failed to initialize google.genai client: {type(e).__name__} - {e}")
                self.client = None
        elif HAS_LEGACY_GENAI:
            try:
                legacy_genai.configure(api_key=self.api_key)
                logger.info(f"Initialized legacy google.generativeai client with model: {self.model}")
            except Exception as e:
                logger.warning(f"Failed to configure legacy_genai: {type(e).__name__} - {e}")

    def generate_response(
        self,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate response from Google Gemini API with fallback retry support.

        :param message: User message string
        :param history: Optional list of past messages
        :param system_prompt: Optional override for system instruction
        :param temperature: Optional generation temperature
        :param max_tokens: Optional token limit
        :return: Generated text reply
        :raises ValueError: Missing prompt
        :raises RuntimeError: API communication failure
        """
        if not message or not isinstance(message, str) or not message.strip():
            raise ValueError("Message is required and must be a non-empty string.")

        if not self.is_valid_key(self.api_key):
            raise ValueError("Gemini API key is not configured. Please set GEMINI_API_KEY in .env or settings.")

        # Map non-standard custom strings (e.g. gemini-3.6-flash, gemini-3.5-flash) to official API model IDs
        primary_model = self.model
        if "3.6" in primary_model or "3.5" in primary_model:
            primary_model = "gemini-1.5-flash"

        # Candidate models to try in sequence
        models_to_try = [primary_model]
        for fb in Config.GEMINI_FALLBACK_MODELS:
            if fb not in models_to_try:
                models_to_try.append(fb)

        last_error = None
        for current_model in models_to_try:
            try:
                return self._invoke_model(
                    model_name=current_model,
                    message=message.strip(),
                    history=history,
                    system_prompt=system_prompt or self.system_instruction,
                    temperature=temperature if temperature is not None else Config.GEMINI_TEMPERATURE,
                    max_tokens=max_tokens if max_tokens is not None else Config.GEMINI_MAX_TOKENS
                )
            except Exception as e:
                last_error = e
                logger.warning(f"Failed generating response with model '{current_model}': {e}. Trying fallback if available.")

        # If all models failed, raise the final error
        raise RuntimeError(f"Google Gemini Error: {str(last_error)}")

    def _invoke_model(
        self,
        model_name: str,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        """Internal dispatch to official SDK, legacy SDK, or REST API."""
        # 1. Primary path: Official modern google-genai SDK
        if HAS_GOOGLE_GENAI and self.client:
            try:
                contents = self._build_genai_contents(message, history)
                config_kwargs = {
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                }
                if system_prompt:
                    config_kwargs["system_instruction"] = system_prompt

                config_obj = genai_types.GenerateContentConfig(**config_kwargs)
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config_obj
                )
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                logger.warning(f"Google GenAI SDK call failed: {e}. Falling back to REST.")

        # 2. Secondary path: Legacy google.generativeai SDK
        if HAS_LEGACY_GENAI:
            try:
                legacy_genai.configure(api_key=self.api_key)
                gen_config = legacy_genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens
                )
                model_instance = legacy_genai.GenerativeModel(
                    model_name=model_name,
                    system_instruction=system_prompt if system_prompt else None,
                    generation_config=gen_config
                )

                if history and len(history) > 0:
                    formatted_history = []
                    for item in history:
                        role = "user" if item.get("role") in ["user", "human"] else "model"
                        content = item.get("content") or item.get("parts", [""])[0]
                        if isinstance(content, list):
                            content = " ".join(str(p) for p in content)
                        formatted_history.append({"role": role, "parts": [str(content)]})
                    chat = model_instance.start_chat(history=formatted_history)
                    response = chat.send_message(message)
                else:
                    response = model_instance.generate_content(message)

                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                logger.warning(f"Legacy Gemini SDK call failed: {e}. Falling back to REST.")

        # 3. Direct HTTP REST fallback (100% resilient & dependency-free)
        return self._http_rest_generate(model_name, message, history, system_prompt, temperature, max_tokens)

    def _http_rest_generate(
        self,
        model_name: str,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        """Call Google Generative Language REST endpoint directly."""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.api_key}"

        contents = []
        if history:
            for item in history:
                role = "user" if item.get("role") in ["user", "human"] else "model"
                text_content = item.get("content") or item.get("text") or ""
                if isinstance(text_content, list):
                    text_content = " ".join(str(p) for p in text_content)
                if text_content:
                    contents.append({
                        "role": role,
                        "parts": [{"text": str(text_content)}]
                    })

        contents.append({
            "role": "user",
            "parts": [{"text": message.strip()}]
        })

        payload: Dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
                "topP": Config.GEMINI_TOP_P,
                "topK": Config.GEMINI_TOP_K
            }
        }

        if system_prompt:
            payload["systemInstruction"] = {
                "parts": [{"text": system_prompt.strip()}]
            }

        headers = {"Content-Type": "application/json"}

        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                try:
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    return text.strip()
                except (KeyError, IndexError):
                    raise RuntimeError("Received invalid response structure from Gemini REST API.")
            else:
                err_msg = f"HTTP {resp.status_code}"
                try:
                    err_json = resp.json()
                    if "error" in err_json and "message" in err_json["error"]:
                        err_msg = err_json["error"]["message"]
                except Exception:
                    pass
                raise RuntimeError(err_msg)

        except requests.exceptions.ConnectionError:
            raise RuntimeError("Network Connection Error: Unable to connect to Google Gemini servers. Please verify your internet connection.")
        except requests.exceptions.Timeout:
            raise RuntimeError("Request Timeout: Google Gemini API took too long to respond.")
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Connection error to Google Gemini API: {str(e)}")

    def _build_genai_contents(
        self,
        message: str,
        history: Optional[List[Dict[str, Any]]] = None
    ) -> List[Any]:
        """Format history and prompt into google-genai Content objects."""
        contents = []
        if history:
            for item in history:
                role = "user" if item.get("role") in ["user", "human"] else "model"
                text_content = item.get("content") or item.get("text") or ""
                if isinstance(text_content, list):
                    text_content = " ".join(str(p) for p in text_content)
                if text_content:
                    contents.append(
                        genai_types.Content(
                            role=role,
                            parts=[genai_types.Part.from_text(text=str(text_content))]
                        )
                    )

        contents.append(
            genai_types.Content(
                role="user",
                parts=[genai_types.Part.from_text(text=message.strip())]
            )
        )
        return contents