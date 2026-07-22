# Multi-Tenant Enterprise LLM Observability & RAG Platform

An end-to-end, enterprise-grade RAG and LLMOps observability platform featuring **DeepEval** for LLM response evaluations, **OpenLLMetry (Traceloop)** for OpenTelemetry trace portability, **Langfuse** for full trace visualization, hybrid retrieval, agentic workflows, real-time streaming, and interactive dashboard analytics.

---

## 🏗️ System Architecture & End-to-End Flow

```text
                                  User Browser / Client
                                            │
                                Next.js 15 Dashboard
                             (fde_system_rag_frontend:3000)
                                            │
                               JWT Bearer & Tenant Context
                                            │
                              FastAPI Gateway & Router
                             (fde_system_rag_backend:8000)
                                            │
        ┌───────────────────────────────────┼───────────────────────────────────┐
        │                                   │                                   │
 📊 DeepEval Framework           🤖 LangGraph Agent Loop           📡 OpenLLMetry & Langfuse
(Faithfulness, Relevancy,       (Planner ➔ Retrieve ➔ Tool        (OpenTelemetry Portability,
 Context Metrics Engine)         ➔ Answer ➔ Stream)                 Langfuse US Cloud Tracing)
        │                                   │                                   │
        └───────────────────────────────────┼───────────────────────────────────┘
                                            │
                              🔍 Hybrid Retrieval Engine
                       (BM25 tsvector + Vector pgvector + RRF Rerank)
                                            │
                           PostgreSQL 16 + pgvector Database
                             (fde_system_rag_postgres:5432)
                               (fde_system_rag_db)
                                            │
                           Ollama Engine (http://localhost:11434)
                    (nomic-embed-text:latest & llama3.2:1b)
```

---

## ⚡ Tech Stack

| Component | Technology |
| :--- | :--- |
| **LLM Model** | `llama3.2:1b` (served locally via Ollama) |
| **Embedding Model** | `nomic-embed-text:latest` (served locally via Ollama, 768-dim) |
| **Backend API** | FastAPI (Python 3.12/3.13, Uvicorn, Pydantic v2) |
| **Frontend UI** | Next.js 15 (App Router, React 19, TypeScript, Vanilla CSS) |
| **Vector & Primary DB** | PostgreSQL 16 + `pgvector` |
| **Agent Framework** | LangGraph (StateGraph + MemorySaver checkpointer) |
| **Observability Tracing** | **Langfuse v4+** (`https://us.cloud.langfuse.com` export, metadata & session attribution) |
| **OTel Instrumentation** | **OpenLLMetry** (Traceloop OpenTelemetry SDK for trace portability) |
| **LLM Evaluation** | **DeepEval** (Confident AI evaluation metrics: Faithfulness, Relevancy, Contextual Relevance) |
| **Task Queue & Cache** | Redis 7 + ARQ (Async Redis Queue) |
| **Streaming Protocol** | Server-Sent Events (SSE) NDJSON Stream |
| **Containerization** | Docker & Docker Compose |
| **Testing** | Playwright (Headed Chromium UI E2E), pytest & DeepEval evaluation suite |

---

## 🚀 Key Platform Capabilities

### 1. Langfuse Observability & Tracing Best Practices (`app/chat/tracing.py`)
- Full trace visibility integrated across LangChain/LangGraph agent execution loops.
- **User & Session Attribution**: Attaches `langfuse_user_id` and `langfuse_session_id` (`thread_id`) via `RunnableConfig(metadata={...})`.
- **Feature Tagging**: Adds tags (`["rag-chat", "langgraph-agent"]`) to filter traces by feature.
- **Queue Flushing**: Automatic `flush_langfuse()` execution in streaming handlers.
- Configured out-of-the-box for **Langfuse US Cloud** (`https://us.cloud.langfuse.com`).

### 2. DeepEval Response Evaluation (`app/evaluation/`)
- Automated response quality testing using DeepEval metrics:
  - **FaithfulnessMetric**: Verifies that LLM answers do not contain hallucinations relative to retrieved context.
  - **AnswerRelevancyMetric**: Measures how directly the LLM answer addresses the user prompt.
  - **ContextualRelevanceMetric**: Evaluates the precision of retrieved context chunks.
- Interactive **DeepEval Dashboard** (`/evaluations`) for live evaluation testing.

### 3. OpenLLMetry Telemetry Portability (`app/monitoring/openllmetry.py`)
- Standardized OpenTelemetry tracing powered by the Traceloop SDK.
- Export traces to any OTLP-compliant collector (Traceloop, Datadog, Honeycomb, Dynatrace).
- Status monitor exposed via `/api/v1/monitoring/telemetry/status` and **OpenLLMetry Telemetry Dashboard** (`/telemetry`).

### 4. Hybrid Retrieval & Reranker Engine (`app/retrieval/`)
- **BM25 Search**: PostgreSQL `tsvector` and `ts_rank` keyword matching.
- **Vector Search**: Cosine similarity via `pgvector`.
- **Reciprocal Rank Fusion (RRF)**: Merges BM25 and vector rank ordering.

### 5. Multi-Tenant Enterprise Security
- Strict data isolation per tenant across users, chat threads, and vector document stores.
- Role-Based Access Control (`RBAC`) protecting endpoints.

---

## 🌐 Frontend UI Dashboard Structure

The Next.js 15 frontend provides a modern dashboard:

- **`/chat`**: Interactive chat interface with thread history, streaming AI responses, and document uploads.
- **`/evaluations`**: Live DeepEval testing playground with metric cards (Faithfulness, Relevancy, Contextual Relevance).
- **`/telemetry`**: OpenLLMetry Telemetry Status Dashboard displaying trace exporter status and endpoint configurations.

---

## 🧪 Testing & Verification

### 1. Pytest Evaluation & Langfuse Tracing Suite
```bash
PYTHONPATH=backend /opt/anaconda3/bin/pytest tests/evals/ -v
```
**Output:**
```text
============================= test session starts ==============================
tests/evals/test_chat_langfuse_tracing.py::test_langfuse_callback_handler_initialization PASSED [ 25%]
tests/evals/test_chat_langfuse_tracing.py::test_chat_stream_attaches_langfuse_tracing PASSED [ 50%]
tests/evals/test_deepeval_suite.py::test_deepeval_evaluation_suite PASSED [ 75%]
tests/evals/test_deepeval_suite.py::test_deepeval_hallucination_detection PASSED [100%]

============================== 4 passed in 7.85s ===============================
```

### 2. Headed Playwright E2E UI Test
```bash
PYTHONPATH=llm-ops-observability/backend:llm-ops-observability /opt/anaconda3/bin/pytest llm-ops-observability/tests/e2e/test_playwright_ui.py -v -p no:conftest
```
Runs a visual Chromium browser test (`headless=False`) executing login, navigation, new thread creation, and streaming chat assertions.

---

## 🛠️ How to Run Locally

### Prerequisites
- Docker & Docker Compose
- Local Ollama instance (`http://localhost:11434`)

### Step 1: Pull Local Models via Ollama
```bash
ollama pull llama3.2:1b
ollama pull nomic-embed-text:latest
```

### Step 2: Configure Environment Variables
Create or verify `.env` file in the root directory:
```env
LANGFUSE_PUBLIC_KEY=pk-lf-a4da3f20-be64-4480-b19f-3d7aefeb6198
LANGFUSE_SECRET_KEY=sk-lf-5f4fedf9-6ff3-4cf8-9ccc-63d27043fba6
LANGFUSE_HOST=https://us.cloud.langfuse.com

OPENLLMETRY_ENABLED=true
TRACELOOP_BASE_URL=https://api.traceloop.com

DEEPEVAL_THRESHOLD=0.7
```

### Step 3: Start Infrastructure with Docker Compose
```bash
docker compose up -d --build
```

Access the application services:
- **Next.js Frontend**: `http://localhost:3000`
- **FastAPI OpenAPI Documentation**: `http://localhost:8000/api/v1/docs`
- **Langfuse US Cloud Dashboard**: `https://us.cloud.langfuse.com`

---

## 📂 Repository Structure

```text
backend/
    app/
        chat/           # RAG chat streaming, Langfuse tracing & session handlers
        evaluation/     # DeepEval evaluation metrics & API endpoints
        monitoring/     # OpenLLMetry telemetry status & metrics
        auth/           # JWT authentication & RBAC dependencies
        db/             # PostgreSQL 16 + pgvector models & checkpointer
        ingestion/      # Document ingestion pipeline
        retrieval/      # BM25 + Vector + RRF hybrid retriever
frontend/               # Next.js 15 App Router frontend dashboard
    src/
        app/            # App Router pages (/chat, /evaluations, /telemetry)
        components/     # UI components & sidebar navigation
tests/                  # DeepEval pytest suite & Playwright E2E UI automation
docker-compose.yml      # Multi-container orchestration
```
