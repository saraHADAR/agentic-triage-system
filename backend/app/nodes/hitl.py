"""
Node 4: HITL Node
Human-In-The-Loop - אישור אנושי לפני שלוח
"""

from typing import Literal


# Store pending approvals (in production: database)
PENDING_APPROVALS = {}


def should_require_hitl(
    output_type: str,
    confidence: float,
    category: str
) -> bool:
    """
    Determine if human approval is needed
    """
    # Always require HITL for:
    # - Spam/escalations
    # - Low confidence
    # - Bug reports
    
    if output_type == "escalation":
        return True
    
    if confidence < 0.7:
        return True
    
    if category == "bug":
        return True
    
    return False


def create_approval_task(
    request_id: str,
    content: str,
    output_type: str,
    category: str
) -> str:
    """
    Create a pending approval task
    Returns: task_id
    """
    task_id = f"approval_{request_id}"
    PENDING_APPROVALS[task_id] = {
        "request_id": request_id,
        "content": content,
        "output_type": output_type,
        "category": category,
        "status": "pending",
        "approved_by": None
    }
    return task_id


def approve_task(task_id: str, approved: bool, approver_id: str = "admin") -> bool:
    """
    Approve or reject a task
    """
    if task_id in PENDING_APPROVALS:
        PENDING_APPROVALS[task_id]["status"] = "approved" if approved else "rejected"
        PENDING_APPROVALS[task_id]["approved_by"] = approver_id
        return True
    return False


def get_task_status(task_id: str) -> dict | None:
    """
    Get approval task status
    """
    return PENDING_APPROVALS.get(task_id)


def list_pending_tasks() -> list:
    """
    List all pending approval tasks
    """
    return [
        (task_id, task)
        for task_id, task in PENDING_APPROVALS.items()
        if task["status"] == "pending"
    ]
