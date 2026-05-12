"""
BACKEND ARCHITECTURE GUIDE
Agentic Triage System - Backend Documentation
"""

# ============================================================================
# 1. ENTRY POINT: main.py
# ============================================================================
# 
# FastAPI server that orchestrates the 4-node workflow
# 
# Key Endpoints:
#   POST /triage                    - Main workflow (SSE streaming)
#   GET /pending-approvals          - List HITL tasks
#   POST /approve/{task_id}         - Approve/reject HITL task
#   GET /health                     - Health check
#
# Flow:
#   1. Receive TriageRequest (user_id, message, language)
#   2. Stream workflow progress via SSE
#   3. Execute: Router → Worker → Evaluator → HITL
#   4. Return final response


# ============================================================================
# 2. DATA MODELS: app/models.py
# ============================================================================
#
# Pydantic models for type safety:
#
#   CategoryEnum: support, bug, inquiry, spam
#   RouterOutput: category, confidence, reasoning
#   WorkerOutput: content, type (auto_reply|github_issue|escalation)
#   EvaluatorOutput: is_approved, feedback, corrections_needed
#   TriageRequest: user_id, message, language
#   TriageResponse: request_id, final_output, category, status


# ============================================================================
# 3. LLM INTEGRATION: app/utils/llm.py
# ============================================================================
#
# OpenAI API wrapper with two modes:
#
#   call_claude_structured()
#   ├─ Uses JSON extraction from response
#   ├─ Perfect for: router, evaluator (structured data)
#   └─ Returns: dict
#
#   call_claude_text()
#   ├─ Returns raw text
#   ├─ Perfect for: worker (full responses)
#   └─ Returns: str


# ============================================================================
# 4. NODE 1: ROUTER - app/nodes/router.py
# ============================================================================
#
# Purpose: Classify incoming messages
# Input: user_message, language
# Output: RouterOutput (category + confidence)
#
# System Prompt: "You are a customer service router AI"
# Categories:
#   - "support": Hours, billing, general help
#   - "bug": Technical issues, broken features
#   - "inquiry": Product questions, info requests
#   - "spam": Ads, irrelevant content
#
# Example:
#   Input: "הכפתור הכחול לא עובד"
#   Output: category=bug, confidence=0.95


# ============================================================================
# 5. NODE 2: WORKER - app/nodes/worker.py
# ============================================================================
#
# Purpose: Generate response content
# Input: user_message, router_output
# Output: WorkerOutput (content + type)
#
# System Prompts per category:
#   - support: Professional, helpful
#   - bug: GitHub issue format (Description, Steps, Expected, Actual)
#   - inquiry: Knowledgeable, friendly
#   - spam: Polite but firm
#
# Output Types:
#   - auto_reply: Send directly to user
#   - github_issue: Create technical issue
#   - escalation: Requires human review


# ============================================================================
# 6. NODE 3: EVALUATOR - app/nodes/evaluator.py
# ============================================================================
#
# Purpose: Quality check ("The Judge")
# Input: worker_output, router_output, user_message
# Output: EvaluatorOutput (approved + feedback)
#
# Checks:
#   1. Appropriateness to category
#   2. Clarity and professionalism
#   3. Completeness
#   4. No harmful content
#
# If not approved:
#   → Returns feedback
#   → In production: Loop back to Worker with corrections
#
# Confidence Threshold:
#   - High confidence (>0.85): Direct to user
#   - Medium (0.7-0.85): Check with evaluator
#   - Low (<0.7): Escalate to HITL


# ============================================================================
# 7. NODE 4: HITL - app/nodes/hitl.py
# ============================================================================
#
# Purpose: Human-In-The-Loop approval
#
# When to escalate to HITL:
#   1. Output type = escalation (spam, high-risk)
#   2. Low confidence (<0.7)
#   3. Bug reports (technical risk)
#
# HITL Functions:
#   - should_require_hitl(): Determine if human approval needed
#   - create_approval_task(): Store pending task
#   - approve_task(): Admin approves/rejects
#   - list_pending_tasks(): Get pending approvals
#
# Future: Replace in-memory storage with database


# ============================================================================
# 8. SERVER-SENT EVENTS (SSE)
# ============================================================================
#
# Real-time updates to frontend:
#
# Stream Format:
#   data: {"node": "Router", "status": "Done", "category": "bug", ...}
#   data: {"node": "Worker", "status": "Done", "type": "github_issue"}
#   data: {"node": "Evaluator", "status": "Done", "approved": true}
#   data: {"node": "HITL", "status": "Waiting for approval", "task_id": "..."}
#   data: {"node": "Final", "status": "Done", "response": {...}}
#
# Benefits:
#   - No polling needed
#   - Real-time feedback
#   - Progressive disclosure


# ============================================================================
# 9. ENVIRONMENT VARIABLES
# ============================================================================
#
# .env file should contain:
#   ANTHROPIC_API_KEY=sk_live_...
#   BACKEND_HOST=0.0.0.0
#   BACKEND_PORT=8000
#   MODEL_NAME=claude-3-5-sonnet-20241022


# ============================================================================
# 10. RUNNING THE BACKEND
# ============================================================================
#
# Local development:
#   cd backend
#   pip install -r requirements.txt
#   export ANTHROPIC_API_KEY=your_key
#   python main.py
#
# Docker:
#   docker-compose up api
#
# Test:
#   curl -X POST http://localhost:8000/triage \
#     -H "Content-Type: application/json" \
#     -d '{"user_id":"test","message":"hello","language":"en"}'
#
#
# ============================================================================
# 11. ERROR HANDLING
# ============================================================================
#
# Current: Basic try-catch
# Future improvements:
#   - Retry logic with exponential backoff
#   - Fallback responses if OpenAI fails
#   - Error logging to database
#   - Alert system for critical failures
#
#
# ============================================================================
# 12. SCALABILITY NOTES
# ============================================================================
#
# Current State: Single server, in-memory storage
#
# For Production:
#   1. Add PostgreSQL for HITL task persistence
#   2. Use Redis for caching responses
#   3. Add message queue (RabbitMQ) for async processing
#   4. Implement rate limiting
#   5. Add authentication/authorization
#   6. Use Kubernetes for orchestration
#   7. Add monitoring (Prometheus, Grafana)
"""

pass
