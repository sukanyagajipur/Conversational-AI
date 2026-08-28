import re
from typing import Dict, Any, List, Optional


class NLPService:
    """
    Lightweight Natural Language Processing (NLP) service.
    Handles:
    - User intent detection (coding, explanation, creative, math, greetings, general)
    - Token estimation & context size monitoring
    - Smart prompt formatting and enhancement
    """

    # Keyword patterns for rule-based fast intent classification
    INTENT_PATTERNS = {
        "greeting": [
            r"\b(hello|hi|hey|greetings|good\s+(morning|afternoon|evening))\b"
        ],
        "coding": [
            r"\b(python|javascript|java|c\+\+|html|css|sql|rust|go|typescript|docker|git|api|function|class|bug|error|code|algorithm|script|endpoint|react|flask)\b",
            r"(```|\{|\}|def\s+|const\s+|import\s+|SELECT\s+)"
        ],
        "math_logic": [
            r"\b(calculate|equation|integral|derivative|algebra|matrix|solve|geometry|formula|proof|statistics|probability)\b",
            r"(\d+\s*[\+\-\*\/\^]\s*\d+)"
        ],
        "creative_writing": [
            r"\b(story|poem|essay|script|dialogue|lyrics|write\s+a\s+(post|article|letter|email)|blog|creative)\b"
        ],
        "explanation": [
            r"\b(explain|how\s+does|why\s+is|what\s+is|define|difference\s+between|tutorial|guide|teach\s+me)\b"
        ]
    }

    @classmethod
    def detect_intent(cls, text: str) -> str:
        """
        Classify the primary intent of user input.

        :param text: User input string
        :return: Detected intent string
        """
        if not text or not isinstance(text, str):
            return "general"

        text_lower = text.lower()

        # Check coding first as it's common
        for pattern in cls.INTENT_PATTERNS["coding"]:
            if re.search(pattern, text_lower):
                return "coding"

        for intent, patterns in cls.INTENT_PATTERNS.items():
            if intent == "coding":
                continue
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return intent

        return "general"

    @staticmethod
    def estimate_tokens(text: str) -> int:
        """
        Approximate token count for a given text string.
        Rule of thumb: ~4 characters per token in English.

        :param text: Input string
        :return: Estimated integer token count
        """
        if not text:
            return 0
        return max(1, int(len(text) / 4))

    @staticmethod
    def estimate_history_tokens(history: Optional[List[Dict[str, Any]]]) -> int:
        """
        Estimate total tokens in conversation history list.

        :param history: List of message dictionaries
        :return: Total estimated tokens
        """
        if not history:
            return 0

        total = 0
        for item in history:
            content = item.get("content") or item.get("text") or ""
            if isinstance(content, list):
                content = " ".join(str(c) for c in content)
            total += NLPService.estimate_tokens(str(content))
        return total

    @classmethod
    def enhance_system_prompt(cls, base_prompt: str, intent: str) -> str:
        """
        Dynamically enrich system prompt based on detected user intent.

        :param base_prompt: Base persona / system instructions
        :param intent: Detected intent
        :return: Enhanced system prompt
        """
        intent_hints = {
            "coding": "\nNote: The user is asking for technical / code assistance. Provide clean, well-structured code snippets with clear explanations.",
            "math_logic": "\nNote: The user has a mathematical or logical query. Show step-by-step reasoning clearly.",
            "creative_writing": "\nNote: The user is requesting creative text. Use vivid, engaging, and expressive tone.",
            "explanation": "\nNote: The user wants an explanation. Provide intuitive analogies and clear structured breakdowns."
        }

        hint = intent_hints.get(intent, "")
        return f"{base_prompt.strip()}{hint}"
