# System Architecture

## High-Level Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                        USER / ADMIN                             │
│                    (Browser / Streamlit)                        │
└────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
          ┌─────────▼────────┐  ┌──────▼──────────┐
          │  Submit Request  │  │ Pending         │
          │  (Tab 1)         │  │ Approvals       │
          │                  │  │ (Tab 2)         │
          └─────────┬────────┘  └──────┬──────────┘
                    │                   │
                    └─────────┬─────────┘
                              │ HTTP + SSE
                    ┌─────────▼──────────────┐
                    │   FRONTEND (8501)     │
                    │   Streamlit UI        │
                    └─────────┬──────────────┘
                              │ JSON + SSE
                    ┌─────────▼──────────────┐
                    │   BACKEND (8000)      │
                    │   FastAPI Server      │
                    ├───────────────────────┤
                    │ ┌─ Node 1: Router     │
                    │ ├─ Node 2: Worker     │
                    │ ├─ Node 3: Evaluator  │
                    │ ├─ Node 4: HITL       │
                    │ └─ Storage: In-Memory │
                    └─────────┬──────────────┘
                              │ API Call
                    ┌─────────▼──────────────┐
                    │  OpenAI API           │
                    │  (gpt-4o-mini)        │
                    └───────────────────────┘
```

## Request-Response Flow (SSE Streaming)

```
1. CLIENT SENDS REQUEST
   ├─ POST /triage
   └─ {"user_id": "...", "message": "...", "language": "..."}

2. SERVER ACCEPTS & RETURNS STREAM
   └─ Content-Type: text/event-stream

3. ROUTER NODE
   ├─ data: {"node": "Router", "status": "Processing"}
   ├─ [OpenAI LLM Call] → Classify message
   └─ data: {"node": "Router", "status": "Done", "category": "bug", ...}

4. WORKER NODE
   ├─ data: {"node": "Worker", "status": "Processing"}
   ├─ [OpenAI LLM Call] → Generate response
   └─ data: {"node": "Worker", "status": "Done", "type": "github_issue"}

5. EVALUATOR NODE
   ├─ data: {"node": "Evaluator", "status": "Processing"}
   ├─ [OpenAI LLM Call] → Quality check
   └─ data: {"node": "Evaluator", "status": "Done", "approved": true}

6. HITL NODE (Optional)
   ├─ If requires_hitl():
   │  ├─ data: {"node": "HITL", "status": "Waiting for approval"}
   │  ├─ Create approval task
   │  └─ Store in PENDING_APPROVALS
   └─ Else:
      └─ data: {"node": "HITL", "status": "Skipped"}

7. FINAL OUTPUT
   ├─ data: {"node": "Final", "status": "Done", "response": {...}}
   └─ Connection closes

8. ADMIN CAN APPROVE/REJECT
   └─ POST /approve/{task_id}?approved=true
```

## Orchestration State Machine

```
                    ┌─ Input Message
                    │
            ┌───────▼────────┐
            │   ROUTER       │
            │   Classify     │
            └───────┬────────┘
                    │
                    │ category + confidence
                    │
            ┌───────▼────────┐
            │   WORKER       │
            │   Generate     │
            └───────┬────────┘
                    │
                    │ content + type
                    │
            ┌───────▼────────┐
            │   EVALUATOR    │
            │   Quality      │
            └───────┬────────┘
                    │
            ┌───────┴────────┐
            │                │
        (approved)      (not approved)
            │                │
            │         [Return to Worker
            │          with feedback]
            │
    ┌───────▼────────┐
    │   HITL NODE    │
    │   Check        │
    └───────┬────────┘
            │
    ┌───────┴────────┐
    │                │
  (required)    (not required)
    │                │
┌───▼──┐        ┌────▼────┐
│WAIT  │        │AUTO     │
│FOR   │        │SEND     │
│ADMIN │        │         │
│      │        └────┬────┘
└───┬──┘             │
    │         [OUTPUT READY]
    │
┌───▼──────────┐
│ ADMIN ACTION │
│              │
├─ APPROVE ────┼─────► [SEND]
│              │
└─ REJECT  ────┼─────► [RETURN TO WORKER]
               │
           [OUTPUT READY]
```

## Data Model Relationships

```
┌──────────────┐
│TriageRequest │
├──────────────┤
│user_id   ◄──┤─── "user_123"
│message   ◄──┤─── "הכפתור לא עובד"
│language  ◄──┤─── "he" or "en"
└────┬─────────┘
     │
     │ processes to
     │
     ▼
┌─────────────────┐
│ RouterOutput    │
├─────────────────┤
│category     ◄──┤─── CategoryEnum.BUG
│confidence   ◄──┤─── 0.92
│reasoning    ◄──┤─── "זה דיווח על תקלה"
└────┬────────────┘
     │
     │ feeds to
     │
     ▼
┌─────────────────┐
│ WorkerOutput    │
├─────────────────┤
│content      ◄──┤─── "תוכן התשובה המלא"
│type         ◄──┤─── "github_issue"
│metadata    ◄──┤─── {...}
└────┬────────────┘
     │
     │ evaluated by
     │
     ▼
┌──────────────────┐
│EvaluatorOutput   │
├──────────────────┤
│is_approved   ◄──┤─── true/false
│feedback      ◄──┤─── "תשובה טובה"
│corrections   ◄──┤─── null or "תיקן..."
└────┬─────────────┘
     │
     │ passed to
     │
     ▼
┌────────────────────┐
│ TriageResponse     │
├────────────────────┤
│request_id      ◄──┤─── UUID
│user_id         ◄──┤─── "user_123"
│final_output    ◄──┤─── "The response"
│category        ◄──┤─── CategoryEnum
│requires_human  ◄──┤─── true/false
│status          ◄──┤─── "completed"
└────────────────────┘
```

## Component Interaction Diagram

```
                    FRONTEND
                   (Streamlit)
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        │         ┌─────▼─────┐    ┌───▼─────┐
        │         │  Tab 1    │    │  Tab 2  │
        │         │  Submit   │    │ Approvals│
        │         │ Request   │    │         │
        │         └─────┬─────┘    └───┬─────┘
        │               │              │
        │    ┌──────────┴──────────┬───┴───┐
        │    │                    │       │
        │  POST /triage       GET /pending
        │    │                    │   POST /approve
        │    │                    │
        ▼    ▼                    ▼
    ┌─────────────────────────────────────┐
    │         BACKEND (FastAPI)            │
    ├─────────────────────────────────────┤
    │                                      │
    │  ┌──────────────────────────────┐   │
    │  │  Request Handler             │   │
    │  │  - Validate input            │   │
    │  │  - Generate request_id       │   │
    │  │  - Start workflow            │   │
    │  └──────────┬───────────────────┘   │
    │             │                        │
    │  ┌──────────▼───────────────────┐   │
    │  │  Workflow Orchestrator       │   │
    │  │  - Sequence nodes            │   │
    │  │  - Stream updates via SSE    │   │
    │  │  - Handle retries            │   │
    │  └──────────┬───────────────────┘   │
    │             │                        │
    │  ┌──────────┼───────────────────┐   │
    │  │          │                   │   │
    │  ▼          ▼                   ▼   │
    │ ┌───────┐ ┌───────┐ ┌────────┐    │
    │ │Router │ │Worker │ │Evaluator│  │
    │ │ Node  │ │ Node  │ │ Node   │   │
    │ └───────┘ └───────┘ └────────┘    │
    │                                    │
    │  ┌──────────────────────────────┐  │
    │  │  HITL Manager                │  │
    │  │  - Check escalation criteria │  │
    │  │  - Create approval tasks     │  │
    │  │  - Store in DB (future)      │  │
    │  └──────────────────────────────┘  │
    │                                    │
    │  ┌──────────────────────────────┐  │
    │  │  In-Memory Storage           │  │
    │  │  PENDING_APPROVALS = {...}   │  │
    │  └──────────────────────────────┘  │
    │                                    │
    └─────────────────────────────────────┘
            │                │
            │ LLM calls      │ returns
            │                │
            ▼                ▼
        ┌──────────────────────────┐
        │  Claude API (Anthropic)  │
        │  - call_claude_text()    │
        │  - call_claude_structured│
        └──────────────────────────┘
```

## Execution Timeline (Sequence Diagram)

```
Client          Frontend        Backend         OpenAI API
  │                 │               │                 │
  │ 1. Send msg     │               │                 │
  ├────────────────>│               │                 │
  │                 │ 2. POST /triage
  │                 ├──────────────>│                 │
  │                 │ 3. Open SSE stream (200 OK)     │
  │                 │<──────────────┤                 │
  │                 │               │                 │
  │                 │ 4. Router processing            │
  │                 │               ├────────────────>│
  │  5. SSE Update  │               │ (Classify msg)  │
  │  (Router: Done) │<──────────────┤<────────────────┤
  │<────────────────┤               │                 │
  │                 │               │                 │
  │                 │ 6. Worker processing            │
  │                 │               ├────────────────>│
  │  7. SSE Update  │               │ (Generate resp) │
  │  (Worker: Done) │<──────────────┤<────────────────┤
  │<────────────────┤               │                 │
  │                 │               │                 │
  │                 │ 8. Evaluator processing         │
  │                 │               ├────────────────>│
  │  9. SSE Update  │               │ (Check quality) │
  │  (Evaluator)    │<──────────────┤<────────────────┤
  │<────────────────┤               │                 │
  │                 │               │                 │
  │ 10. SSE Update  │               │                 │
  │  (HITL: Waiting)│<──────────────┤                 │
  │<────────────────┤               │                 │
  │                 │               │                 │
  │ 11. Admin goes to Tab 2, approves task             │
  ├────────────────>│               │                 │
  │                 │ 12. POST /approve/{task_id}     │
  │                 ├──────────────>│                 │
  │                 │               │                 │
  │ 13. SSE Update  │               │                 │
  │  (Final: Done)  │<──────────────┤                 │
  │<────────────────┤               │                 │
  │                 │ 14. Stream closed               │
  │                 │<──────────────┤                 │
  │                 │               │                 │
```

## Database Schema (Future)

```sql
-- Triage Requests Table
CREATE TABLE triage_requests (
    id UUID PRIMARY KEY,
    user_id VARCHAR(255),
    message TEXT,
    language VARCHAR(10),
    created_at TIMESTAMP,
    status VARCHAR(50) -- pending, completed, rejected
);

-- Workflow Results Table
CREATE TABLE workflow_results (
    id UUID PRIMARY KEY,
    request_id UUID REFERENCES triage_requests(id),
    router_category VARCHAR(50),
    router_confidence FLOAT,
    worker_content TEXT,
    worker_type VARCHAR(50),
    evaluator_approved BOOLEAN,
    evaluator_feedback TEXT,
    final_output TEXT,
    created_at TIMESTAMP
);

-- HITL Approvals Table
CREATE TABLE hitl_approvals (
    id UUID PRIMARY KEY,
    request_id UUID REFERENCES triage_requests(id),
    task_id VARCHAR(255) UNIQUE,
    status VARCHAR(50) -- pending, approved, rejected
    approved_by VARCHAR(255),
    approved_at TIMESTAMP,
    created_at TIMESTAMP
);

-- Audit Log Table
CREATE TABLE audit_log (
    id BIGSERIAL PRIMARY KEY,
    request_id UUID,
    event VARCHAR(255),
    details TEXT,
    created_at TIMESTAMP
);
```

## Docker Networking

```
┌─────────────────────────────────────────────────┐
│       triage-network (Docker Bridge)            │
├─────────────────────────────────────────────────┤
│                                                 │
│ ┌─────────────────────────────────────────┐    │
│ │  api (FastAPI)                          │    │
│ │  Container: triage-api                  │    │
│ │  Internal: http://api:8000              │    │
│ │  External: http://localhost:8000        │    │
│ │                                         │    │
│ │  Env vars: ANTHROPIC_API_KEY, .env      │    │
│ └─────────────────────────────────────────┘    │
│                                                 │
│ ┌─────────────────────────────────────────┐    │
│ │  client (Streamlit)                     │    │
│ │  Container: triage-ui                   │    │
│ │  Internal: http://client:8501           │    │
│ │  External: http://localhost:8501        │    │
│ │                                         │    │
│ │  Calls: http://api:8000 (internal DNS) │    │
│ └─────────────────────────────────────────┘    │
│                                                 │
└─────────────────────────────────────────────────┘
         ▲                              ▲
         │ :8000                        │ :8501
    Browser/Client          Browser/Admin Interface
```

## Error Handling Flow

```
┌────────────────────────┐
│  Request Received      │
└────────┬───────────────┘
         │
         ▼
    ┌─────────┐
    │ Validate│
    └────┬────┘
         │
    ┌────┴────────────┐
    │                 │
    ▼                 ▼
(Valid)           (Invalid)
    │                 │
    │              [HTTPException
    │               Bad Request]
    │
    ▼
┌───────────────────┐
│ Execute Router    │
└────┬──────────────┘
     │
  ┌──┴────────────────┐
  │                   │
  ▼                   ▼
(Success)         (OpenAI Error)
  │                   │
  │              [Log Error]
  │              [Return error SSE]
  │              [Fallback response]
  │
  ▼
[Continue workflow]
```

---

## Key Architectural Principles

1. **Separation of Concerns**: Each node has single responsibility
2. **Orchestration over Choreography**: Central coordinator (FastAPI)
3. **Streaming for UX**: SSE for real-time updates
4. **Type Safety**: Pydantic models for all data
5. **Scalability**: Ready for database, queues, distributed processing
6. **Resilience**: Error handling, fallbacks, logging
7. **Auditability**: Every step logged for debugging

---

## Performance Considerations

- **Router**: ~500ms (OpenAI API call)
- **Worker**: ~1000ms (longer content generation)
- **Evaluator**: ~500ms (quality check)
- **HITL**: Instant (just store task)
- **Total (auto-approved)**: ~2 seconds
- **Total (HITL required)**: 2+ seconds + wait time

## Scaling Strategy

1. **Horizontal**: Multiple FastAPI instances + load balancer
2. **Caching**: Redis for frequently asked questions
3. **Queue**: RabbitMQ for async processing
4. **Database**: PostgreSQL for persistent storage
5. **Monitoring**: Prometheus + Grafana
6. **Logging**: ELK stack (Elasticsearch, Logstash, Kibana)
