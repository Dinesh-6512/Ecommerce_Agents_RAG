# Coding Guide

## Backend Files (`backend/`)
- `backend/.python-version` — Pins Python `3.11.9`.
- `backend/.env` — Stores `DATABASE_URL`, `SECRET_KEY`, `GROQ_API_KEY`, and `GROQ_MODEL` (never committed or hardcoded).
- `backend/requirements.txt` — Lists Python dependencies for the FastAPI server and AI agents.
- `backend/database.py` — Loads `backend/.env`, creates the Neon PostgreSQL engine, `SessionLocal`, `Base`, and `get_db`.
- `backend/models.py` — Defines SQLAlchemy tables: `users`, `products`, `cart`, `cart_items`, `orders`, `order_items`.
- `backend/schemas.py` — Defines Pydantic request and response models.
- `backend/auth.py` — Handles password hashing (`bcrypt`), JWT creation/verification (`pyjwt`), and `get_current_user` / `get_admin_user` dependencies.
- `backend/main.py` — Initializes FastAPI, creates tables and seeds sample/demo data on startup, and exposes API routes.
- `backend/test_groq.py` — Temporary script to verify the Groq LLM connection.

## AI Agent Files (`backend/ai_agent/`)
- `backend/ai_agent/llm.py` — Loads `GROQ_API_KEY` and `GROQ_MODEL` from `backend/.env` and returns a `ChatGroq` instance.
- `backend/ai_agent/state.py` — Defines `AgentState` (`TypedDict`) shared across agents.
- `backend/ai_agent/orchestrator.py` — Orchestrator agent (routes questions to the right agent).
- `backend/ai_agent/product_agent.py` — Product Search agent.
- `backend/ai_agent/cart_agent.py` — Cart agent.
- `backend/ai_agent/order_agent.py` — Order agent.
- `backend/ai_agent/manuals_agent.py` — Product Manuals agent (delegates to Agentic RAG).
- `backend/ai_agent/tracing.py` — Langfuse tracing, startup auth check, scoring, and flush helpers.
- `backend/shop_service.py` — Shared database queries/updates for products, cart, and orders.

## RAG Files (`backend/rag/`)
- `backend/rag/create_manuals.py` — Generates synthetic PDF manuals for up to 5 products into `frontend/public/manuals/`.
- `backend/rag/build_knowledge_base.py` — Reads PDF manuals, cleans and chunks them by heading, and stores them in `backend/rag/chroma_db`.
- `backend/rag/agentic_rag.py` — LangGraph Agentic RAG flow for product manual questions (check, query, Chroma search, 1 retry, grounded answer with sources).
- `backend/try_flow.py` — Temporary CLI script to test the Agentic RAG flow step by step.

## Docker Files
- `docker-compose.yml` — Runs `backend` (port 8000) and `frontend` (port 5173 -> 80) together.
- `backend/Dockerfile` — Python 3.11 slim image running FastAPI via `uvicorn`.
- `frontend/Dockerfile` & `frontend/nginx.conf` — Builds the React app and serves it with nginx SPA routing.
- `backend/.dockerignore` & `frontend/.dockerignore` — Excludes `.env`, `node_modules`, `venv`, `__pycache__`, and `.git` from images.
