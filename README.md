# Agentic Triage System

Smart customer support routing system using AI orchestration.

## Architecture

```
[Input] → [Router Node] → [Worker Node] → [Evaluator Node] → [HITL Node] → [Output]
```

### Components

1. **Router Node**: Classifies incoming messages into categories (support, bug, inquiry, spam)
2. **Worker Node**: Generates appropriate response (auto-reply, GitHub issue, escalation)
3. **Evaluator Node**: Quality check - validates response appropriateness
4. **HITL Node**: Human-In-The-Loop - requests human approval when needed

### Technologies

- **Backend**: FastAPI + Python
- **Frontend**: Streamlit
- **LLM**: OpenAI (gpt-4o-mini)
- **Streaming**: Server-Sent Events (SSE)
- **Containerization**: Docker + Docker Compose

## Setup

### 1. Clone/Extract Project

```bash
cd agentic-triage-system
```

### 2. Create .env file

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key from https://platform.openai.com/api-keys
```

### 3. Install Dependencies (without Docker)

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend (in new terminal)
cd frontend
pip install -r requirements.txt
```

### 4. Configure API Key

Create `.env` file:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key from https://platform.openai.com/api-keys
OPENAI_API_KEY=sk_...
```

```bash
docker-compose up --build
```

This will start:
- API: http://localhost:8000
- UI: http://localhost:8501

## Usage

### Submit a Request

1. Open UI: http://localhost:8501
2. Enter customer message
3. Watch real-time workflow progression
4. For HITL tasks: Approve from "Pending Approvals" tab

### Run Tests

```bash
python test_cases.py http://localhost:8000
```

This runs 10 test cases covering:
- Business hours inquiry
- Bug reports
- Spam detection
- Angry customers
- Incomplete information
- Multi-language support
- Code help
- Hallucination handling
- Security injection attempts

## API Endpoints

- `POST /triage` - Submit a message (SSE streaming response)
- `GET /pending-approvals` - List pending HITL tasks
- `POST /approve/{task_id}` - Approve/reject a task
- `GET /health` - Health check

## Project Structure

```
agentic-triage-system/
├── backend/
│   ├── app/
│   │   ├── nodes/          # Router, Worker, Evaluator, HITL
│   │   ├── utils/          # LLM integration
│   │   └── models.py       # Pydantic models
│   ├── main.py             # FastAPI app
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   └── app.py          # Streamlit UI
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
├── .env.example
├── test_cases.py
└── README.md
```

## Features

✅ Real-time SSE streaming
✅ Multi-language support
✅ Structured outputs with Claude
✅ Quality evaluation loop
✅ Human-in-the-loop approval
✅ Docker containerization
✅ Comprehensive test suite

## Next Steps

- Add database for persistence
- Implement email notifications
- Add GitHub integration (create real issues)
- Analytics dashboard
- Admin interface for HITL approvals
- Rate limiting and authentication
