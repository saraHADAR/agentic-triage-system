"""
FastAPI Server for Agentic Triage System
Orchestrates Router → Worker → Evaluator → HITL workflow
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import asyncio
import json
import uuid
from typing import AsyncGenerator

from app.models import TriageRequest, TriageResponse
from app.nodes import (
    router_node,
    worker_node,
    evaluator_node,
    should_require_hitl,
    create_approval_task,
    list_pending_tasks
)

app = FastAPI(title="Agentic Triage System")


async def triage_workflow(request: TriageRequest) -> AsyncGenerator[str, None]:
    """
    Execute the full triage workflow with SSE updates
    """
    request_id = str(uuid.uuid4())
    
    try:
        # Event 1: Router Node
        yield f"data: {json.dumps({'node': 'Router', 'status': 'Processing', 'request_id': request_id})}\n\n"
        await asyncio.sleep(0.5)  # Simulate processing
        
        router_output = router_node(request.message, request.language)
        yield f"data: {json.dumps({'node': 'Router', 'status': 'Done', 'category': router_output.category.value, 'confidence': router_output.confidence})}\n\n"
        
        # Event 2: Worker Node
        yield f"data: {json.dumps({'node': 'Worker', 'status': 'Processing'})}\n\n"
        await asyncio.sleep(0.5)
        
        worker_output = worker_node(request.message, router_output, request.language)
        yield f"data: {json.dumps({'node': 'Worker', 'status': 'Done', 'type': worker_output.type})}\n\n"
        
        # Event 3: Evaluator Node
        yield f"data: {json.dumps({'node': 'Evaluator', 'status': 'Processing'})}\n\n"
        await asyncio.sleep(0.5)
        
        evaluator_output = evaluator_node(worker_output, router_output, request.message)
        yield f"data: {json.dumps({'node': 'Evaluator', 'status': 'Done', 'approved': evaluator_output.is_approved, 'feedback': evaluator_output.feedback})}\n\n"
        
        # If not approved, retry (simplified - in production use loop)
        if not evaluator_output.is_approved and evaluator_output.corrections_needed:
            yield f"data: {json.dumps({'node': 'Evaluator', 'status': 'Corrections needed', 'message': evaluator_output.corrections_needed})}\n\n"
        
        # Event 4: HITL Node
        requires_hitl = should_require_hitl(
            worker_output.type,
            router_output.confidence,
            router_output.category.value
        )
        
        if requires_hitl:
            yield f"data: {json.dumps({'node': 'HITL', 'status': 'Waiting for approval', 'request_id': request_id})}\n\n"
            
            task_id = create_approval_task(
                request_id,
                worker_output.content,
                worker_output.type,
                router_output.category.value
            )
            
            yield f"data: {json.dumps({'node': 'HITL', 'status': 'Task created', 'task_id': task_id})}\n\n"
        else:
            yield f"data: {json.dumps({'node': 'HITL', 'status': 'Skipped (auto-approved)', 'confidence': router_output.confidence})}\n\n"
        
        # Final output
        final_response = TriageResponse(
            request_id=request_id,
            user_id=request.user_id,
            final_output=worker_output.content,
            category=router_output.category,
            requires_human_approval=requires_hitl,
            status="completed"
        )
        
        yield f"data: {json.dumps({'node': 'Final', 'status': 'Done', 'response': final_response.model_dump()})}\n\n"
        
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"


@app.post("/triage")
async def triage(request: TriageRequest):
    """
    Main triage endpoint - returns Server-Sent Events
    """
    return StreamingResponse(
        triage_workflow(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@app.get("/pending-approvals")
async def get_pending_approvals():
    """
    Get list of pending HITL approval tasks
    """
    tasks = list_pending_tasks()
    return {
        "pending_count": len(tasks),
        "tasks": [
            {
                "task_id": task_id,
                "request_id": task[1]["request_id"],
                "category": task[1]["category"],
                "type": task[1]["output_type"]
            }
            for task_id, task in tasks
        ]
    }


@app.post("/approve/{task_id}")
async def approve_task(task_id: str, approved: bool = True):
    """
    Approve or reject a HITL task
    """
    # In production, verify admin permissions
    from app.nodes.hitl import approve_task
    result = approve_task(task_id, approved, approver_id="admin")
    if result:
        return {"status": "updated", "task_id": task_id, "approved": approved}
    raise HTTPException(status_code=404, detail="Task not found")


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
