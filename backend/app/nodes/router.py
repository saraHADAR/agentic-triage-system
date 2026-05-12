"""
Node 1: Router Node
סיווג הפנייה לקטגוריה עם ציון ביטחון
"""

from app.models import RouterOutput, CategoryEnum
from app.utils.llm import call_claude_structured


def router_node(user_message: str, language: str = "he") -> RouterOutput:
    """
    Classify user message into category
    Returns: RouterOutput with category, confidence, and reasoning
    """
    
    system_prompt = """You are a customer service router AI. Your job is to classify incoming messages.

Categories:
- "support": Questions about hours, billing, general help
- "bug": Technical issues, broken features, errors
- "inquiry": Product questions, general information requests
- "spam": Ads, irrelevant content

Return ONLY valid JSON with this structure:
{
    "category": "support|bug|inquiry|spam",
    "confidence": 0.0-1.0,
    "reasoning": "Brief explanation"
}"""

    messages = [
        {
            "role": "user",
            "content": f"Classify this message (language: {language}):\n\n{user_message}"
        }
    ]
    
    result = call_claude_structured(messages, system_prompt)
    
    # Validate and convert
    category = result.get("category", "inquiry")
    if category not in ["support", "bug", "inquiry", "spam"]:
        category = "inquiry"
    
    return RouterOutput(
        category=CategoryEnum(category),
        confidence=min(1.0, max(0.0, float(result.get("confidence", 0.8)))),
        reasoning=result.get("reasoning", "Default classification")
    )
