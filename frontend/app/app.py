"""
Streamlit Frontend for Agentic Triage System
"""

import streamlit as st
import httpx
import json
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Agentic Triage System",
    page_icon="🤖",
    layout="wide"
)

# CSS styling
st.markdown("""
<style>
    .status-done { color: #28a745; font-weight: bold; }
    .status-processing { color: #ffc107; font-weight: bold; }
    .status-waiting { color: #17a2b8; font-weight: bold; }
    .status-error { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Backend URL
BACKEND_URL = "http://localhost:8000"


def main():
    st.title("🤖 Agentic Triage System")
    st.markdown("*Smart customer support routing and orchestration*")
    
    # Create tabs
    tab1, tab2 = st.tabs(["📝 Submit Request", "👤 Pending Approvals"])
    
    with tab1:
        submit_request_tab()
    
    with tab2:
        pending_approvals_tab()


def submit_request_tab():
    """Tab for submitting new triage requests"""
    
    st.subheader("Submit a Customer Request")
    
    col1, col2 = st.columns(2)
    
    with col1:
        user_id = st.text_input("User ID", value="user_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
        language = st.selectbox("Language", ["he", "en"], format_func=lambda x: "עברית" if x == "he" else "English")
    
    with col2:
        st.info("ℹ️ Real-time processing with SSE streaming")
    
    user_message = st.text_area(
        "Customer Message",
        placeholder="Example: 'הכפתור הכחול לא עובד באייפון 15'",
        height=100
    )
    
    if st.button("🚀 Process Request", type="primary"):
        if not user_message.strip():
            st.error("Please enter a message")
            return
        
        # Create request
        request_data = {
            "user_id": user_id,
            "message": user_message,
            "language": language
        }
        
        # Stream results
        st.subheader("Processing Workflow")
        status_placeholder = st.empty()
        log_placeholder = st.empty()
        result_placeholder = st.empty()
        
        logs = []
        current_status = {}
        
        try:
            with httpx.stream(
                "POST",
                f"{BACKEND_URL}/triage",
                json=request_data,
                timeout=30.0
            ) as response:
                for line in response.iter_lines():
                    if line.startswith("data: "):
                        try:
                            data = json.loads(line[6:])
                            
                            if "error" in data:
                                logs.append(f"❌ Error: {data['error']}")
                            else:
                                node = data.get("node", "Unknown")
                                status = data.get("status", "")
                                
                                # Format log entry
                                if status == "Done":
                                    logs.append(f"✅ **{node}**: {status}")
                                    if "category" in data:
                                        logs.append(f"   → Category: {data['category']} (confidence: {data['confidence']:.1%})")
                                    if "type" in data:
                                        logs.append(f"   → Type: {data['type']}")
                                    if "approved" in data:
                                        logs.append(f"   → Approved: {data['approved']}")
                                elif status == "Processing":
                                    logs.append(f"⏳ **{node}**: {status}...")
                                elif "Waiting" in status:
                                    logs.append(f"⏸️ **{node}**: {status}")
                                elif "Corrections" in status:
                                    logs.append(f"🔧 **{node}**: {data.get('message', status)}")
                                elif "Skipped" in status:
                                    logs.append(f"⊘ **{node}**: {status}")
                                else:
                                    logs.append(f"ℹ️ **{node}**: {status}")
                                
                                # Update display
                                log_placeholder.markdown("\n".join(logs))
                                
                                # Show final result
                                if "response" in data:
                                    result_placeholder.success("✅ Request processed successfully!")
                                    result_placeholder.json(data["response"])
                        
                        except json.JSONDecodeError:
                            logs.append(f"⚠️ Could not parse: {line}")
                            log_placeholder.markdown("\n".join(logs))
        
        except Exception as e:
            st.error(f"❌ Connection error: {str(e)}")
            st.info("Make sure the backend server is running on http://localhost:8000")


def pending_approvals_tab():
    """Tab for viewing and approving pending tasks"""
    
    st.subheader("👤 Pending Approvals (HITL)")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("🔄 Refresh"):
            st.rerun()
    
    try:
        response = httpx.get(f"{BACKEND_URL}/pending-approvals", timeout=5.0)
        data = response.json()
        
        pending_count = data.get("pending_count", 0)
        tasks = data.get("tasks", [])
        
        st.metric("Pending Approvals", pending_count)
        
        if tasks:
            st.divider()
            for i, task in enumerate(tasks):
                with st.expander(f"Task: {task['request_id'][:8]}... ({task['category']})"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Task ID**: {task['task_id']}")
                        st.write(f"**Category**: {task['category']}")
                        st.write(f"**Type**: {task['type']}")
                    
                    with col2:
                        if st.button("✅ Approve", key=f"approve_{i}"):
                            approval_response = httpx.post(
                                f"{BACKEND_URL}/approve/{task['task_id']}",
                                params={"approved": True},
                                timeout=5.0
                            )
                            st.success("Approved!")
                            st.rerun()
                        
                        if st.button("❌ Reject", key=f"reject_{i}"):
                            rejection_response = httpx.post(
                                f"{BACKEND_URL}/approve/{task['task_id']}",
                                params={"approved": False},
                                timeout=5.0
                            )
                            st.error("Rejected!")
                            st.rerun()
        else:
            st.info("No pending approvals")
    
    except Exception as e:
        st.error(f"❌ Could not fetch pending approvals: {str(e)}")
        st.info("Make sure the backend server is running")


if __name__ == "__main__":
    main()
