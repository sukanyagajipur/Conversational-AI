import os
import sys

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from nlp_service import NLPService


def test_detect_intent_coding():
    """Test intent detection for coding-related queries."""
    assert NLPService.detect_intent("How do I write a Python function to sort a list?") == "coding"
    assert NLPService.detect_intent("Fix this Flask REST API endpoint bug") == "coding"
    assert NLPService.detect_intent("const x = 10; function test() {}") == "coding"


def test_detect_intent_math():
    """Test intent detection for math / logic queries."""
    assert NLPService.detect_intent("Calculate 25 * 40 - 15") == "math_logic"
    assert NLPService.detect_intent("Solve this quadratic equation: x^2 + 5x + 6 = 0") == "math_logic"


def test_detect_intent_creative():
    """Test intent detection for creative writing queries."""
    assert NLPService.detect_intent("Write a short story about an astronaut on Mars") == "creative_writing"
    assert NLPService.detect_intent("Compose a poem about the sunrise") == "creative_writing"


def test_detect_intent_greeting():
    """Test intent detection for greetings."""
    assert NLPService.detect_intent("Hello there! Good morning") == "greeting"
    assert NLPService.detect_intent("Hi assistant") == "greeting"


def test_estimate_tokens():
    """Test token estimation logic."""
    assert NLPService.estimate_tokens("") == 0
    assert NLPService.estimate_tokens("Hello world") >= 1
    long_text = "A" * 400
    assert NLPService.estimate_tokens(long_text) == 100


def test_enhance_system_prompt():
    """Test dynamic prompt enhancement based on detected intent."""
    base = "You are a helpful assistant."
    enhanced_code = NLPService.enhance_system_prompt(base, "coding")
    assert "code assistance" in enhanced_code

    enhanced_math = NLPService.enhance_system_prompt(base, "math_logic")
    assert "step-by-step reasoning" in enhanced_math
