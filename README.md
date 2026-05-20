# AI Business Assistant Platform MVP

A production-ready MVP for an AI Business Assistant tailored for SMEs. The platform includes a Multi-Agent system powered by LangGraph, full RAG capabilities, Lead Capture, Dashboard Analytics, and Workflow Automations.

## Tech Stack
- **Backend:** FastAPI, PostgreSQL, ChromaDB, LangGraph, Langchain, JWT Auth.
- **Frontend:** React (Vite), Vanilla CSS (Premium Glassmorphism UI).
- **Infrastructure:** Docker & Docker Compose.

## Features
1. **Multi-Agent Orchestration:** Planner -> Extractor -> Executor -> Validator workflow using LangGraph.
2. **Lead Capture:** Automatically detects and extracts leads (name, email, classification) during conversations.
3. **RAG Pipeline:** Document upload and semantic retrieval using ChromaDB and OpenAI Embeddings.
4. **Workflow Automations:** Real integrations with Gmail (email summarization), Google Calendar (booking from conversation), and Google Sheets (lead sync).
5. **Memory Layers:** Short-term memory (session-based conversation tracking) and long-term memory (persisted user profile history).
6. **Admin Dashboard:** Visualizes AI metrics, leads, conversations, and workflows.
7. **Premium UI:** Custom dark mode glassmorphism design.

## Prerequisites
- Docker and Docker Compose
- Node.js (v18+)
- Python 3.11+
- OpenAI API Key

## Installation & Setup

### 1. Environment Variables
In the `backend` directory, copy the example environment file:
```bash
cp .env.example .env
```
Then fill in the values in your new `.env` file. Do NOT use default secret keys in production.

### 2. Run Infrastructure (Postgres Database)
From the root directory:
```bash
docker-compose up -d db
```

### 3. Setup Backend
Open a terminal in the `backend` folder:
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations (ensure docker db is running)
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
*Alternatively, you can run the full backend via docker:* `docker-compose up backend`

### 4. Setup Frontend
Open a terminal in the `frontend` folder:
```bash
npm install
npm run dev
```

