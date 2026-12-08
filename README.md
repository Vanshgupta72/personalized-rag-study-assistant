# Personalized RAG-Based Study Assistant

[![CI](https://github.com/Vanshgupta72/personalized-rag-study-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/Vanshgupta72/personalized-rag-study-assistant/actions/workflows/ci.yml)

A full-stack AI study assistant that lets learners upload their own study materials, ask questions grounded in those materials, and receive explanations shaped by their learning preferences.

The project explores **Retrieval-Augmented Generation (RAG) + learner personalization**: retrieved material remains the primary factual source, while saved preferences and request-specific instructions influence how an answer is explained.

> **Project status:** Active development. This repository contains a working application structure and implementation; deployment and production readiness should be evaluated for your own environment.

## Table of contents

- [What it does](#what-it-does)
- [Core workflow](#core-workflow)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [API overview](#api-overview)
- [Important implementation notes](#important-implementation-notes)
- [Current scope and limitations](#current-scope-and-limitations)
- [Contributors](#contributors)

## What it does

- **Upload study material:** accepts text-based PDF and PPTX files.
- **Process documents:** extracts text, splits it into overlapping chunks, generates embeddings, and stores those chunks in ChromaDB.
- **Ask questions:** retrieves relevant chunks from the learner's uploaded material and passes the retrieved context to the language model.
- **Personalize explanations:** uses saved language and explanation preferences, learning-profile information, recent learning activity, and query-specific instructions.
- **Organize learning:** supports subjects, topics, conversations, and learning-history records.
- **Manage accounts:** provides registration, login, and JWT-protected endpoints.

## Core workflow

### Document ingestion

```text
PDF / PPTX upload
       |
       v
Text extraction
       |
       v
Text cleaning and overlapping chunking
       |
       v
Sentence-transformer embeddings
       |
       v
ChromaDB vector storage
```

The current chunking implementation uses a default chunk size of 1,000 characters with a 200-character overlap. The embedding model is `all-MiniLM-L6-v2`.

### Question answering

```text
Student question
       |
       v
JWT authentication + user context
       |
       v
Preference merge + query scope
       |
       v
Semantic retrieval from ChromaDB
       |
       v
RAG prompt construction
       |
       v
Ollama / configured local Qwen model
       |
       v
Answer + retrieved source metadata
```

Retrieval can be narrowed by subject and topic. The retrieval query includes the authenticated user's ID in its ChromaDB metadata filter.

## Architecture

```mermaid
flowchart TD
    U[Student] --> F[React Frontend]
    F --> API[FastAPI Backend]
    API --> AUTH[JWT Authentication]
    API --> PG[(PostgreSQL)]
    API --> DOC[Document Processing]
    DOC --> EXT[PDF / PPTX Text Extraction]
    EXT --> CH[Chunking]
    CH --> EMB[Sentence Transformers]
    EMB --> VDB[(ChromaDB)]
    API --> RET[Semantic Retrieval]
    VDB --> RET
    PG --> CTX[User Context and Preferences]
    RET --> PROMPT[RAG Prompt Construction]
    CTX --> PROMPT
    PROMPT --> LLM[Ollama / Qwen]
    LLM --> API
    API --> F
```

**Storage responsibilities**

- **PostgreSQL:** users, documents, subjects, topics, conversations, messages, learning history, and preferences.
- **ChromaDB:** embedded document chunks with metadata used for retrieval and user-level filtering.
- **Local filesystem:** uploaded source documents under `data/uploads/` and the persistent ChromaDB directory configured by `VECTOR_DB_PATH`.

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, Axios, React Router |
| Backend | Python, FastAPI, Uvicorn |
| Authentication | JWT, password hashing with Argon2 via pwdlib |
| Relational database | PostgreSQL, SQLAlchemy |
| Vector database | ChromaDB |
| Embeddings | Sentence Transformers — `all-MiniLM-L6-v2` |
| Document processing | PyMuPDF, python-pptx |
| LLM runtime | Ollama, configured Qwen model |
| Configuration | Pydantic Settings, python-dotenv |

## Repository structure

```text
personalized-rag-study-assistant/
├── backend/
│   └── app/
│       ├── api/routes/       # Auth, chat, documents, subjects, topics, etc.
│       ├── core/             # Application configuration
│       ├── db/               # SQLAlchemy database setup
│       ├── models/           # Database models
│       ├── schemas/          # Request and response schemas
│       └── services/         # RAG, retrieval, embeddings, preferences, etc.
├── frontend/
│   ├── src/
│   │   ├── api/              # Backend API clients
│   │   ├── assets/
│   │   ├── App.jsx
│   │   └── App.css
│   └── package.json
├── docs/                     # Project and architecture notes
├── migrations/               # Database migration files
├── scripts/
│   └── create_tables.py      # Create SQLAlchemy tables
├── .env.example
├── alembic.ini
└── README.md
```

## Getting started

### Prerequisites

Install the following before starting:

- Python 3.10 or later
- Node.js and npm compatible with the Vite version in `frontend/package.json`
- PostgreSQL
- Ollama
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Vanshgupta72/personalized-rag-study-assistant.git
cd personalized-rag-study-assistant
```

Run the following commands from the repository root unless a step says otherwise.

### 2. Create and activate a Python environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install backend dependencies

```bash
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` in the repository root:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Edit `.env` and set at least:

- `DATABASE_URL`: your PostgreSQL connection string.
- `JWT_SECRET`: a unique, strong secret for signing access tokens.
- `VECTOR_DB_PATH`: local persistent storage path for ChromaDB.
- `OLLAMA_BASE_URL` and `OLLAMA_MODEL`: Ollama endpoint and model name, if using values other than the defaults.

Do not commit your real `.env` file or credentials.

### 5. Create the PostgreSQL database

Create an empty PostgreSQL database (for example, `study_assistant`) and make sure the `DATABASE_URL` in `.env` points to it.

Then create the application's SQLAlchemy tables from the repository root:

```bash
python -m scripts.create_tables
```

### 6. Set up the local LLM

Start Ollama, then pull the model configured in `.env.example`:

```bash
ollama pull qwen2.5:1.5b-instruct
```

The current LLM service sends chat requests to Ollama's `/api/chat` endpoint. Make sure Ollama is running and the configured model is available before asking questions.

### 7. Start the backend

From the repository root:

```bash
uvicorn backend.app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`.

FastAPI interactive API documentation is available at:

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### 8. Start the frontend

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite prints the local frontend URL in the terminal (normally `http://localhost:5173`).

The current Axios client is configured to call the backend at `http://127.0.0.1:8000`. Update `frontend/src/api/axios.js` if your backend runs at a different address.

## Configuration

The root `.env.example` documents the current configuration keys:

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application display name |
| `ENVIRONMENT` | Runtime environment label |
| `DATABASE_URL` | PostgreSQL connection URL |
| `JWT_SECRET` | Secret used to sign JWT access tokens |
| `VECTOR_DB_PATH` | Persistent ChromaDB directory |
| `LLM_API_KEY` | Reserved/configuration field in the settings |
| `OLLAMA_BASE_URL` | Ollama server URL |
| `OLLAMA_MODEL` | Model served by Ollama |
| `OLLAMA_TIMEOUT` | Ollama request timeout |

The current `llm_service.py` implementation uses Ollama. Review that service before assuming that changing `LLM_API_KEY` switches the application to a hosted LLM provider.

## API overview

The FastAPI application currently registers these route groups:

| Route | Purpose |
|---|---|
| `/auth` | Registration, login, current-user profile |
| `/documents` | Upload, list, view, and delete user documents |
| `/chat` | Ask questions using the RAG pipeline |
| `/subjects` | Create, list, and delete subjects |
| `/topics` | Topic management |
| `/preferences` | Read and update learner preferences |
| `/conversations` | List and retrieve conversation history |
| `/context` | User learning context |
| `/learning-history` | Learning activity records |

Open `/docs` while the backend is running for the exact request schemas and endpoint details.

## Important implementation notes

- Uploaded documents are restricted to **PDF and PPTX**, checked against their file signatures, and limited to 25 MiB per file.
- The current extraction code reads document text; it does not implement OCR for scanned PDFs or extract text embedded only in images.
- Document chunks carry metadata including user ID, document ID, filename, and optional subject/topic IDs.
- The RAG prompt instructs the model to use retrieved study material as the primary factual source and to acknowledge when the retrieved material is insufficient.
- Saved preferences and instructions for an individual question are handled separately by the preference-merge logic.
- The application is configured for local development. Review authentication, error handling, deployment configuration, and data protection before exposing an instance publicly.

## Current scope and limitations

This is an evolving project, not a claim of production readiness. The current implementation focuses on the core document-ingestion, retrieval, chat, account, and personalization workflow.

Potential next steps include richer evaluation of retrieval quality, automated tests across the complete user flow, OCR for scanned material, deployment documentation, and further refinement of personalization behavior.

## Contributors

- **Vansh Gupta**
- **Aman Kumar**

---

Built as an ongoing exploration of practical RAG systems, backend engineering, and personalized AI learning experiences.

## Automated checks

GitHub Actions compiles backend Python files, runs isolated tests for document-upload validation, chunking, and request-scoped preference behavior, and runs the frontend ESLint and Vite production build on pushes and pull requests to `main`.

The workflow does not claim end-to-end integration coverage for PostgreSQL, ChromaDB, Ollama, complete PDF/PPTX ingestion, or live model inference. Those components require configured services, documents, and a locally available LLM runtime.
