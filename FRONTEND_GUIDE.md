"""
FRONTEND ARCHITECTURE GUIDE
Agentic Triage System - Frontend Documentation
"""

# ============================================================================
# 1. OVERVIEW: frontend/app/app.py
# ============================================================================
#
# Streamlit web application - Real-time UI for the triage system
#
# Features:
#   ✅ Submit customer requests
#   ✅ Watch workflow in real-time via SSE
#   ✅ Review and approve HITL tasks
#   ✅ Display results with JSON formatting
#
# URL: http://localhost:8501


# ============================================================================
# 2. TAB 1: "📝 Submit Request"
# ============================================================================
#
# Purpose: User interface for submitting new requests
#
# Components:
#   - User ID field (auto-generated or custom)
#   - Language selector (Hebrew/English)
#   - Message textarea
#   - Process button
#
# Interaction Flow:
#   1. User enters customer message
#   2. Clicks "🚀 Process Request"
#   3. Frontend sends to backend API
#   4. Display real-time SSE updates
#   5. Show final response
#
# SSE Event Handling:
#   Each event contains: {node, status, ...metadata}
#   
#   Format examples:
#   ✅ Router: Done (category, confidence)
#   ⏳ Worker: Processing...
#   ✅ Evaluator: Done (approved, feedback)
#   ⏸️ HITL: Waiting for approval
#
# Display Elements:
#   - Progress log (updated in real-time)
#   - Result JSON (formatted nicely)
#   - Error messages


# ============================================================================
# 3. TAB 2: "👤 Pending Approvals (HITL)"
# ============================================================================
#
# Purpose: Admin interface for approving/rejecting tasks
#
# Components:
#   - Refresh button
#   - Pending count metric
#   - Task list with expanders
#   - Approve/Reject buttons per task
#
# Interaction Flow:
#   1. Admin opens "Pending Approvals" tab
#   2. Clicks "Refresh" to fetch latest tasks
#   3. Expands task to see details
#   4. Clicks "Approve" or "Reject"
#   5. Task status updates
#   6. UI reruns to show updated list
#
# Task Details:
#   - Task ID
#   - Request ID (first 8 chars shown)
#   - Category (support, bug, inquiry, spam)
#   - Type (auto_reply, github_issue, escalation)
#   - Content preview (if available)


# ============================================================================
# 4. STYLING & UX
# ============================================================================
#
# Color Scheme:
#   ✅ Green (#28a745): Success/Done
#   ⏳ Yellow (#ffc107): Processing
#   ⏸️ Blue (#17a2b8): Waiting/Info
#   ❌ Red (#dc3545): Error
#
# Emojis (for clarity):
#   🤖 Title
#   📝 Submit tab
#   👤 Approvals tab
#   ✅ Success
#   ❌ Error
#   ⏳ Processing
#   🔄 Refresh
#   🚀 Action button
#
# Layout:
#   - Wide layout for better space
#   - Expanders for task details
#   - JSON pretty-printing for results
#   - Info boxes for guidance


# ============================================================================
# 5. BACKEND INTEGRATION
# ============================================================================
#
# Backend URL: http://localhost:8000
#
# Endpoints called from frontend:
#
#   1. POST /triage (SSE)
#      Request: {"user_id": "...", "message": "...", "language": "..."}
#      Response: Stream of "data: {...}" events
#
#   2. GET /pending-approvals
#      Response: {
#        "pending_count": 3,
#        "tasks": [
#          {"task_id": "...", "request_id": "...", "category": "...", ...}
#        ]
#      }
#
#   3. POST /approve/{task_id}
#      Params: approved=true|false
#      Response: {"status": "updated", "task_id": "...", "approved": ...}


# ============================================================================
# 6. ERROR HANDLING
# ============================================================================
#
# Network Errors:
#   → Display:ction error: ..."
#   → Hint: "Make sure the backend server is running..."
#
# JSON Parsing Errors:
#   → Log: "⚠️ Could not parse: ..."
#   → Continue with next event
#
# Missing Fields:
#   → Use defaults (e.g., status="Unknown")
#   → Handle gracefully without crashing


# ============================================================================
# 7. RUNNING FRONTEND
# ============================================================================
#
# Local Development:
#   cd frontend
#   pip install -r requirements.txt
#   streamlit run app/app.py
#
#   Then visit: http://localhost:8501
#
# Docker:
#   docker-compose up client
#
# Configuration:
#   Environment variables:
#   - BACKEND_URL: Backend API address (default: http://localhost:8000)


# ============================================================================
# 8. STREAMLIT SPECIFICS
# ============================================================================
#
# Key Functions Used:
#
#   st.set_page_config()      → Set page title, icon, layout
#   st.markdown()             → Render HTML/CSS
#   st.title(), st.subheader() → Headings
#   st.text_input()           → Text field
#   st.text_area()            → Multi-line text
#   st.selectbox()            → Dropdown
#   st.button()               → Click button
#   st.tabs()                 → Tab interface
#   st.columns()              → Layout columns
#   st.placeholder()          → Dynamic update zones
#   st.expander()             → Collapsible section
#   st.metric()               → Display KPI
#   st.json()                 → Pretty-print JSON
#   st.error(), st.success(), st.info() → Messages
#   st.rerun()                → Refresh page
#
# Streaming with httpx:
#
#   with httpx.stream("POST", url, ...) as response:
#       for line in response.iter_lines():
#           if line.startswith("data: "):
#               data = json.loads(line[6:])
#               # Process event


# ============================================================================
# 9. FUTURE ENHANCEMENTS
# ============================================================================
#
# User Interface:
#   - [ ] Workflow diagram visualization
#   - [ ] Message history
#   - [ ] Export results to PDF
#   - [ ] Dark mode
#
# Features:
#   - [ ] User authentication
#   - [ ] Different admin roles
#   - [ ] Filter/search pending tasks
#   - [ ] Bulk approve/reject
#   - [ ] Email notifications
#
# Performance:
#   - [ ] Caching layer
#   - [ ] Pagination for large lists
#   - [ ] WebSocket instead of SSE (if needed)


# ============================================================================
# 10. DEPLOYMENT
# ============================================================================
#
# Docker Compose (recommended):
#   docker-compose up
#
# Separate Deployments:
#   Frontend: Streamlit Cloud, Heroku, AWS
#   Backend: FastAPI on cloud (EC2, Google Cloud Run, etc.)
#
# Port Mappings:
#   Backend API: 8000
#   Frontend UI: 8501
#   Both should be accessible from frontend


# ============================================================================
# 11. TESTING FRONTEND
# ============================================================================
#
# Manual Testing:
#   1. Submit simple message (support)
#   2. Submit bug report
#   3. Submit spam
#   4. Watch HITL task creation
#   5. Approve/reject task
#   6. Verify status updates
#
# Automated Testing (Selenium):
#   - Future: Add Selenium tests for Streamlit UI


# ============================================================================
# 12. TROUBLESHOOTING
# ============================================================================
#
# Problem: "Connection refused"
#   → Check if backend is running on :8000
#   → Check firewall settings
#   → Verify BACKEND_URL in code
#
# Problem: "Port already in use"
#   → Change port in docker-compose or Streamlit config
#   → Kill existing process: lsof -i :8501
#
# Problem: "No pending tasks showing"
#   → Submit a request that requires HITL (bug report, low confidence)
#   → Refresh the page
#   → Check backend logs
"""

pass
