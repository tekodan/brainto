# AGENTS.md

## Project Overview

Local Retrieval-Augmented Generation (RAG) assistant for PDF Q&A where all processing stays on-machine.
- **Stack**: Python + FastAPI (`main.py`), PyMuPDF (`pymupdf`), ChromaDB, Ollama (`nomic-embed-text` + `llama3.2:1b`), vanilla HTML/JS/CSS frontend (`static/`), Docker Compose.
- **Note**: `CLAUDE.md` also exists in this repo; keep both aligned with `core/config.py` and `docker-compose.yml`.

## Architecture & Directory Structure

Three Docker Compose services:
- `api` (FastAPI, host `:8000`) — PDF ingestion, SSE streaming chat, metrics, static UI
- `chromadb` (host `:8001`, internal `:8000`) — vector store (cosine similarity)
- `ollama` (host `:11435`, internal `:11434`) — local embeddings & LLM generation

```text
rag/
├── main.py                  # FastAPI app factory & dependency injection composition root
├── core/config.py           # Frozen Settings dataclass loaded from env vars
├── models/                  # Pydantic schemas (chat.py, documents.py)
├── repositories/            # ChromaVectorStore (chroma.py), MetricsStore (metrics.py)
├── routers/                 # /chat (SSE), /documents (CRUD), /metrics
├── services/                # Protocols + concrete OllamaEmbedder, OllamaGenerator, RAGService
├── static/                  # Frontend (index.html, assets/app.js, assets/style.css)
├── tests/                   # conftest.py, test_api.py, test_repositories.py
├── docker-compose.yml       # Full 3-service stack
├── Dockerfile               # API container image
├── ollama-entrypoint.sh     # Pulls embed & chat models on first startup
├── Makefile                 # Convenience wrappers for Docker Compose
└── DECISIONS.md             # Architectural decision records
```

### Data Flow

- `POST /documents` → parse PDF (PyMuPDF) → chunk → embed (Ollama) → store in ChromaDB
- `POST /chat` → embed query (Ollama) → similarity search in ChromaDB → stream response via SSE (Ollama)

## Developer Commands

```bash
# Docker Compose (recommended)
make up                  # docker compose up --build -d (UI at http://localhost:8000)
make down                # Stop & remove containers
make logs / make logs-api
make ps / make shell
make clean               # Stop & delete volumes (wipes ChromaDB & Ollama models)

# Local API (without Docker — requires ChromaDB & Ollama running)
pip install -r requirements.txt
uvicorn main:app --reload

# Tests (requires ChromaDB on localhost:8001 and Ollama on localhost:11435)
pytest                                         # All tests
pytest tests/test_repositories.py -v           # Unit tests (MetricsStore + Chroma)
pytest tests/test_api.py -v                    # HTTP integration tests
pytest tests/test_api.py::test_upload_document -v
```

## Config & Environment (`core/config.py`)

| Variable | Default in `core/config.py` | Notes |
|---|---|---|
| `CHROMA_HOST` / `CHROMA_PORT` | `chromadb` / `8000` | Host port is `8001` via Docker Compose |
| `CHROMA_DISTANCE` / `CHROMA_COLLECTION` | `cosine` / `documents` | `cosine`, `l2`, or `ip` |
| `OLLAMA_HOST` | `http://ollama:11434` | Host port is `11435` via Docker Compose |
| `EMBED_MODEL` / `CHAT_MODEL` | `nomic-embed-text` / `llama3.2:1b` | Pulled by `ollama-entrypoint.sh` |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `500` / `50` | Characters per chunk |
| `SIMILARITY_THRESHOLD` / `RETRIEVAL_TOP_K` | `0.8` / `5` | Note: `docker-compose.yml` may override threshold |
| `QUERY_EXPANSION` | `false` | Keep `false` on CPU (avoids 3 extra Ollama calls) |
| `LLM_TEMPERATURE` / `LLM_NUM_CTX` | `0.2` / `4096` | Also `LLM_TOP_P=0.9`, `LLM_REPEAT_PENALTY=1.1` |

## Gotchas

- **SOLID composition root**: Keep concrete backend wiring inside `main.py`. `RAGService` and routers must depend only on the protocols in `services/` (`Embedder`, `Generator`, `VectorStore`), not concrete Chroma/Ollama classes.
- **Host vs. container ports**: Inside Docker, ChromaDB is `:8000` and Ollama is `:11434`. On the host, they map to `:8001` and `:11435` respectively—important when running `pytest` or `uvicorn` locally.
- **First startup delay**: `ollama-entrypoint.sh` downloads `nomic-embed-text` and `llama3.2:1b` on first boot; check `make logs` if `/chat` or `/documents` fails immediately after `make up`.
