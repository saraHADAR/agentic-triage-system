"""
Node 3: Evaluator Node
ביקורת עמיתים - בדיקת איכות התוצר
"""

from app.models import EvaluatorOutput, WorkerOutput, RouterOutput
from app.utils.llm import call_claude_structured


def evaluator_node(
    worker_output: WorkerOutput,
    router_output: RouterOutput,
    user_message: str
) -> EvaluatorOutput:
    """
    Evaluate the quality and appropriateness of worker output
    Returns: EvaluatorOutput with approval status and feedback
    """
    
    system_prompt = """You are a quality assurance evaluator. Judge the response based on:
1. Appropriateness to the category
2. Clarity and professionalism
3. Completeness
4. No harmful content

Return JSON:
{
    "is_approved": true/false,
    "feedback": "What's good or needs improvement",
    "corrections_needed": "If not approved, what to fix" or null
}"""

    messages = [
        {
            "role": "user",
            "content": f"""Original message: {user_message}

Category: {router_output.category.value}
Generated response:
{worker_output.content}

Please evaluate this response."""
        }
    ]
    
    result = call_claude_structured(messages, system_prompt)
    
    return EvaluatorOutput(
        is_approved=result.get("is_approved", True),
        feedback=result.get("feedback", "Good quality response"),
        corrections_needed=result.get("corrections_needed", None)
    )
