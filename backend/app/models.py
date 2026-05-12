from pydantic import BaseModel
from typing import Literal, Optional
from enum import Enum


class CategoryEnum(str, Enum):
    SUPPORT = "support"
    BUG = "bug"
    INQUIRY = "inquiry"
    SPAM = "spam"


class RouterOutput(BaseModel):
    """Output from Router Node"""
    category: CategoryEnum
    confidence: float  # 0.0 - 1.0
    reasoning: str


class WorkerOutput(BaseModel):
    """Output from Worker Node"""
    content: str
    type: Literal["auto_reply", "github_issue", "escalation"]
    metadata: dict


class EvaluatorOutput(BaseModel):
    """Output from Evaluator Node"""
    is_approved: bool
    feedback: str
    corrections_needed: Optional[str] = None


class TriageRequest(BaseModel):
    """Incoming user message"""
    user_id: str
    message: str
    language: str = "he"  # Default Hebrew


class TriageResponse(BaseModel):
    """Final response"""
    request_id: str
    user_id: str
    final_output: str
    category: CategoryEnum
    requires_human_approval: bool
    status: str
