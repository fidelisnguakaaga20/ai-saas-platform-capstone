# AI SaaS Platform (Local) — Auth + Vector Search + RAG + Agent

This project runs **fully locally** (no paid APIs, no cloud required) and is demoed via Loom + YouTube.

---

## Demo (Public)
- 🎥 ** code: https://github.com/fidelisnguakaaga20/ai-saas-platform-capstone

- 🎥 **Loom:** https://www.loom.com/share/d87162195b774dbda47fd3f09f1c3b75?from_recorder=1&focus_title=1  
- 🎥 **YouTube (Unlisted):** https://youtu.be/wNZ4honPCjM

---

A production-style **local AI SaaS platform** that combines:
- **Authentication** (JWT)
- **User-isolated vector store** (Chroma per user)
- **Semantic Search** (SentenceTransformers embeddings)
- **RAG Chat** (retrieval + prompt injection + local LLM generation)
- **Tool-Using Agent** (deterministic tools before any LLM calls)
- **Unified Workspace UI** (Next.js multi-mode app)

---

## Tech Stack

### Backend
- Python + **FastAPI**
- **JWT** auth
- **SentenceTransformers** for embeddings
- **Chroma** persistent vector DB (per-user collections)
- Local LLM generation via **transformers** pipeline (currently `gpt2`)

### Frontend
- **Next.js + TypeScript**
- Minimal responsive UI for:
  - 🔎 Search
  - 💬 RAG Chat
  - 🤖 Agent

---

## Architecture (How it works)

### 1) Auth + User Isolation
- `/auth/register` and `/auth/login` issue a JWT access token.
- `/me` verifies token + returns `user_id`.
- Every protected route requires: `Authorization: Bearer <token>`.
- Chroma collections are **per user**: `user_<user_id>`.

### 2) Document Ingestion
- `/documents/upload` accepts `{ title, text }`
- Text is chunked → embedded → stored in Chroma under the user collection.

### 3) Semantic Search
- `/search` embeds the query → retrieves nearest chunks from the user collection.

### 4) RAG Chat
- `/rag/chat` retrieves top chunks → injects them into a strict prompt → generates answer.
- Response includes `answer` + `sources`.

### 5) Agent
- `/agent/run` routes requests to deterministic tools (example: `time`, `calc`) before any LLM calls.

---

## Local Setup

### Prerequisites
- Node.js (LTS)
- Python 3.10+ recommended

---

## Backend (FastAPI)

### 1) Create venv + install deps
From repo root:

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -U pip
pip install -r requirements.txt
2) Run backend
bash
Copy code
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
Backend URL: http://127.0.0.1:8000

Frontend (Next.js)
1) Install deps
From repo root:

bash
Copy code
cd frontend
npm install
2) Run frontend
bash
Copy code
npm run dev
Frontend URL: http://localhost:3000

Quick Test Flow (Exact)
A) Register + Login (PowerShell)
powershell
Copy code
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/auth/register" `
  -Method POST `
  -Headers @{ "Content-Type" = "application/json" } `
  -Body '{"email":"test@local.com","password":"Pass12345!"}'
powershell
Copy code
$LOGIN = Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/auth/login" `
  -Method POST `
  -Headers @{ "Content-Type" = "application/json" } `
  -Body '{"email":"test@local.com","password":"Pass12345!"}'

$TOKEN = $LOGIN.access_token
B) Upload a document
powershell
Copy code
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/documents/upload" `
  -Method POST `
  -ContentType "application/json" `
  -Headers @{ Authorization = "Bearer $TOKEN" } `
  -Body '{"title":"RAG Notes","text":"Retrieval Augmented Generation (RAG) retrieves relevant documents and injects them into an LLM prompt before generation."}'
C) Search
powershell
Copy code
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/search" `
  -Method POST `
  -ContentType "application/json" `
  -Headers @{ Authorization = "Bearer $TOKEN" } `
  -Body '{"query":"what is rag","top_k":5}'
D) RAG Chat
powershell
Copy code
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/rag/chat" `
  -Method POST `
  -ContentType "application/json" `
  -Headers @{ Authorization = "Bearer $TOKEN" } `
  -Body '{"query":"what is rag","top_k":3}'
E) Agent
powershell
Copy code
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/agent/run" `
  -Method POST `
  -ContentType "application/json" `
  -Headers @{ Authorization = "Bearer $TOKEN" } `
  -Body '{"message":"time"}'
Environment Variables
This project is local-first. Frontend can optionally set backend base URL:

Create frontend/.env.local:

env
Copy code
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
Roadmap Alignment
This project is aligned to a structured LLM Engineering roadmap:

FastAPI backend

Auth + user isolation

Embeddings + Chroma vector store

Semantic search

RAG chat

Tool-using agent

Unified multi-feature workspace

Local run + demo video presentation (Loom + YouTube)

License
MIT

yaml
Copy code

---

## 3b) .gitignore (YES, we need it) — root `.gitignore` (copy/paste)

```gitignore
# ===== OS / Editor =====
.DS_Store
Thumbs.db
.vscode/
.idea/

# ===== Logs =====
*.log

# ===== Python =====
__pycache__/
*.py[cod]
*.pyo
*.pyd
.pytest_cache/
.mypy_cache/
.venv/
venv/
env/

# ===== FastAPI / local data =====
backend/chroma_data/
chroma_data/

# ===== Node / Next =====
node_modules/
.next/
out/
frontend/.env.local
frontend/.env.*
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# ===== Build artifacts =====
dist/
build/
