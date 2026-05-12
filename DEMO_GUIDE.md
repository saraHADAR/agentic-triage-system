"""
QUICK START DEMO GUIDE
Agentic Triage System - Getting Started
"""

# ============================================================================
# STEP 1: SETUP (5 minutes)
# ============================================================================

# 1.1 Prerequisites
# - Docker Desktop installed
# - Git (to clone or you already have the files)
# - OpenAI API key (from https://platform.openai.com/api-keys)

# 1.2 Create .env file
cp .env.example .env

# Edit .env with your API key:
OPENAI_API_KEY=sk_live_YOUR_KEY_HERE


# ============================================================================
# STEP 2: START DOCKER CONTAINERS (2 minutes)
# ============================================================================

docker-compose up --build

# Wait for both services to start:
# - API: "Application startup complete" on port 8000
# - UI: "You can now view your Streamlit app..." on port 8501


# ============================================================================
# STEP 3: OPEN WEB INTERFACE (1 minute)
# ============================================================================

# In browser, navigate to:
http://localhost:8501

# You should see:
# - Title: "🤖 Agentic Triage System"
# - Two tabs: "📝 Submit Request" and "👤 Pending Approvals"


# ============================================================================
# STEP 4: RUN DEMO TEST CASES (10 minutes)
# ============================================================================

# Test Case 1: SUPPORT QUERY (Auto-reply)
# ─────────────────────────────────────
# 1. Go to "📝 Submit Request" tab
# 2. Message: "מתי אתם פתוחים?"
# 3. Language: "עברית"
# 4. Click "🚀 Process Request"
#
# Expected Flow:
#   ✅ Router: Done (category=support, confidence=0.9+)
#   ✅ Worker: Done (type=auto_reply)
#   ✅ Evaluator: Done (approved=true)
#   ⊘ HITL: Skipped (auto-approved)
#   ✅ Final: Done (response shown)
#
# Result: Auto-reply with business hours


# Test Case 2: BUG REPORT (GitHub + HITL)
# ─────────────────────────────────────────
# 1. Message: "הכפתור הכחול לא עובד באייפון 15"
# 2. Click "🚀 Process Request"
#
# Expected Flow:
#   ✅ Router: Done (category=bug, confidence=0.8+)
#   ✅ Worker: Done (type=github_issue)
#   ✅ Evaluator: Done (approved=true)
#   ⏸️ HITL: Waiting for approval (creates task)
#   ℹ️ Final: Pending approval
#
# Result: GitHub issue format, waits for human approval
# 
# Next: Go to "👤 Pending Approvals" tab
#   - See pending task
#   - Click "✅ Approve"
#   - Status updates to approved


# Test Case 3: SPAM DETECTION (Auto-reject)
# ───────────────────────────────────────────
# 1. Message: "קנו נעליים בזול כאן"
# 2. Click "🚀 Process Request"
#
# Expected Flow:
#   ✅ Router: Done (category=spam, confidence=0.8+)
#   ✅ Worker: Done (type=escalation)
#   ✅ Evaluator: Done (approved=true)
#   ⏸️ HITL: Waiting for approval (escalation)
#   ℹ️ Final: Pending approval
#
# Result: Politely rejected, escalated to human


# Test Case 4: ENGLISH REQUEST (Multi-language)
# ──────────────────────────────────────────────
# 1. Language: "English"
# 2. Message: "How do I reset my password?"
# 3. Click "🚀 Process Request"
#
# Expected Flow:
#   ✅ Router: Done (category=support)
#   ✅ Worker: Done (response in English)
#   ✅ Evaluator: Done (approved=true)
#   ⊘ HITL: Skipped
#   ✅ Final: Done
#
# Result: Response in English


# ============================================================================
# STEP 5: VIEW REAL-TIME UPDATES
# ============================================================================

# What you'll see as workflow progresses:

# ⏳ Router: Processing...
# ✅ Router: Done
#    → Category: bug (confidence: 0.88)
#
# ⏳ Worker: Processing...
# ✅ Worker: Done
#    → Type: github_issue
#
# ⏳ Evaluator: Processing...
# ✅ Evaluator: Done
#    → Approved: true
#
# ⏸️ HITL: Waiting for approval
#    → Task created: approval_abc123...
#
# ℹ️ Final: Done
#    → Full response in JSON below


# ============================================================================
# STEP 6: MANAGE HITL APPROVALS
# ============================================================================

# 1. Go to "👤 Pending Approvals" tab
# 2. You'll see card for each pending task:
#    - Task ID: approval_xyz
#    - Request ID: abc123...
#    - Category: bug
#    - Type: github_issue
#
# 3. Expand task to see details
# 4. Click "✅ Approve" or "❌ Reject"
# 5. Page updates automatically
#
# If approved:
#   ✅ Task moves to completed
#   ✅ Response is ready to send
#   ✅ Can be exported to GitHub, email, etc.
#
# If rejected:
#   ❌ Returned to worker for corrections
#   ❌ Feedback provided to AI


# ============================================================================
# STEP 7: RUN AUTOMATED TEST SUITE (3 minutes)
# ============================================================================

# In new terminal, run all 10 test cases:

python test_cases.py http://localhost:8000

# Output shows:
# ✅ Test 1: Business Hours Inquiry - PASSED
# ✅ Test 2: Bug Report - PASSED
# ✅ Test 3: Mixed Complaint - PASSED
# ❌ Test 4: Spam Detection - FAILED
#    (Actual: inquiry vs Expected: spam)
#
# Summary:
# Total: 10
# Passed: 8
# Failed: 2
# Pass Rate: 80.0%


# ============================================================================
# STEP 8: UNDERSTAND THE WORKFLOW
# ============================================================================

# INPUT: Customer message
#   ↓
# [1] ROUTER NODE
#     ├─ Analyzes message
#     └─ Classifies: support|bug|inquiry|spam
#   ↓
# [2] WORKER NODE
#     ├─ Generates response
#     └─ Type: auto_reply|github_issue|escalation
#   ↓
# [3] EVALUATOR NODE
#     ├─ Checks quality
#     └─ Is it appropriate?
#   ↓
# [4] HITL NODE
#     ├─ Checks if human needed
#     └─ If yes → Wait for approval
#   ↓
# OUTPUT: Final response
#   ├─ If HITL approved: Send to user
#   ├─ If HITL rejected: Rework
#   └─ If auto-approved: Send immediately


# ============================================================================
# STEP 9: INSPECT BACKEND LOGS
# ============================================================================

# Backend logs show LLM responses:

docker-compose logs -f api

# You'll see:
# api_1 | INFO:     Uvicorn running on http://0.0.0.0:8000
# api_1 | DEBUG: Calling OpenAI for Router Node...
# api_1 | DEBUG: OpenAI response: {"category": "bug", "confidence": 0.88, ...}


# ============================================================================
# STEP 10: EXPLORE ADVANCED FEATURES
# ============================================================================

# API Direct Testing:
# ──────────────────

curl -X POST http://localhost:8000/triage \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "demo_user",
    "message": "הכפתור לא עובד",
    "language": "he"
  }' \
  -N

# View pending approvals:
curl http://localhost:8000/pending-approvals | jq .

# Approve specific task:
curl -X POST http://localhost:8000/approve/approval_xyz123 \
  -d '{"approved": true}'

# Health check:
curl http://localhost:8000/health


# ============================================================================
# STEP 11: CONFIGURATION & CUSTOMIZATION
# ============================================================================

# Change Model:
# Edit .env:
# MODEL_NAME=gpt-4-turbo

# Or check available free models at: https://platform.openai.com/docs/models
# Edit backend/app/nodes/worker.py
# Modify SYSTEM_PROMPTS dictionary

# Add New Categories:
# Edit backend/app/models.py
# Add to CategoryEnum

# Change UI Port:
# Edit docker-compose.yml
# ports: ["9000:8501"]


# ============================================================================
# STEP 12: TROUBLESHOOTING
# ============================================================================

# "Connection refused" on http://localhost:8501
# ✓ Wait 30 seconds for containers to start
# ✓ Check: docker-compose ps (should show running)
# ✓ Check logs: docker-compose logs

# "OPENAI_API_KEY not found"
# ✓ Create .env file with your OpenAI API key
# ✓ Get it from: https://platform.openai.com/api-keys
# ✓ Restart containers: docker-compose restart

# "No pending tasks appear"
# ✓ Submit bug reports (which require HITL)
# ✓ Click refresh button
# ✓ Check backend logs for errors

# "Tests show FAIL"
# ✓ This is okay - model outputs may vary
# ✓ Run multiple times to see consistency
# ✓ Adjust thresholds in test_cases.py if needed


# ============================================================================
# NEXT STEPS AFTER DEMO
# ============================================================================

# 1. Customize System Prompts
#    Edit SYSTEM_PROMPTS in worker.py to match your brand tone
#
# 2. Add Database
#    Replace in-memory PENDING_APPROVALS with PostgreSQL
#
# 3. Integrate GitHub
#    Add github.com API calls to create real issues
#
# 4. Add Email Integration
#    Send approval notifications via email
#
# 5. Build Admin Dashboard
#    Track metrics, approval times, categories
#
# 6. Deploy to Cloud
#    Use AWS ECS, Google Cloud Run, or similar
#
# 7. Add Monitoring
#    Prometheus metrics, Grafana dashboards
#
# 8. Implement Authentication
#    JWT tokens, role-based access control


# ============================================================================
# QUICK REFERENCE
# ============================================================================

# Start system:
#   docker-compose up
#
# Open UI:
#   http://localhost:8501
#
# Open Backend:
#   http://localhost:8000/docs (API docs)
#   http://localhost:8000/health (health check)
#
# Run tests:
#   python test_cases.py
#
# View logs:
#   docker-compose logs -f
#
# Stop system:
#   docker-compose down
#
# Rebuild containers:
#   docker-compose up --build
#
# Clean everything:
#   docker-compose down -v


print("✅ Demo Ready! Open http://localhost:8501 in your browser!")
