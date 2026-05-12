"""
Node 2: Worker Node
יצירת התוכן הגולמי (תשובה או GitHub Issue)
"""

from app.models import WorkerOutput, CategoryEnum, RouterOutput
from app.utils.llm import call_claude_text


SYSTEM_PROMPTS = {
    CategoryEnum.SUPPORT: """You are a professional customer support representative. 
Be helpful, courteous, and concise. Respond in the user's language.
Provide clear answers and next steps.""",
    
    CategoryEnum.BUG: """You are a technical support engineer. 
Create a clear bug report format suitable for GitHub issues.
Include: Description, Steps to Reproduce, Expected Behavior, Actual Behavior.""",
    
    CategoryEnum.INQUIRY: """You are a knowledgeable product specialist.
Answer questions clearly and helpfully.
Suggest additional resources if relevant.""",
    
    CategoryEnum.SPAM: """You are a polite but firm content moderator.
Politely decline and explain why this content is not appropriate."""
}


def worker_node(
    user_message: str,
    router_output: RouterOutput,
    language: str = "he"
) -> WorkerOutput:
    """
    Generate response content based on category
    Returns: WorkerOutput with content and type
    """
    
    category = router_output.category
    system = SYSTEM_PROMPTS.get(category, SYSTEM_PROMPTS[CategoryEnum.INQUIRY])
    
    messages = [
        {
            "role": "user",
            "content": user_message
        }
    ]
    
    content = call_claude_text(messages, system)
    
    # Determine output type
    if category == CategoryEnum.SPAM:
        output_type = "escalation"
    elif category == CategoryEnum.BUG:
        output_type = "github_issue"
    elif category == CategoryEnum.SUPPORT:
        output_type = "auto_reply"
    else:
        output_type = "auto_reply"
    
    return WorkerOutput(
        content=content,
        type=output_type,
        metadata={
            "category": category.value,
            "confidence": router_output.confidence,
            "language": language
        }
    )
