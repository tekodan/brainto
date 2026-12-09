# AGENTS.md

## Project Overview

Personal learning workspace for the **Bootcamp AI Engineer con Python — 2ª Edición: Agentes de IA en Producción** (Código Facilito). It pairs the cloned bootcamp repository (`Bootcamp_AI_Engineer_Codigofacilito_2nd_Gen/`, building the "Agente Operador") with weekly personal study notes in `aprendizaje/` and mentor-mode rules in `GEMINI.md`.

## Critical Rule: Mentor Mode (`GEMINI.md`)

**Read `GEMINI.md` before acting.** In this project, AI agents operate in **Mentor Mode**:
- **Do NOT execute commands or edit bootcamp code/exercises on behalf of the user** unless explicitly asked to do so.
- Guide step-by-step: explain what file to open, what line to change, what command to run, and **why**.
- When the user shares code, terminal output, or errors, explain the root cause and guide them to fix it themselves.
- Prioritize deep understanding (fundamentals, architecture, edge cases) and propose a small hands-on challenge at the end of each topic.
- Maintain weekly Markdown notes in `aprendizaje/semana-XX.md` (key concepts, essential commands, explained code snippets, checklist, and user notes/experiments).

## Directory Structure

- `GEMINI.md` — Project-specific Mentor Mode directives.
- `aprendizaje/` — Weekly study logs (e.g., `semana-01.md`).
- `Bootcamp_AI_Engineer_Codigofacilito_2nd_Gen/` — External cloned Git repository for the bootcamp ("Agente Operador", Python 3.11+ managed with `uv`).
  - `main.py` — CLI entry point for the agent.
  - `core/` — Multi-provider LLM client (`config.py`, `providers.py`, `llm_client.py`), retries, fallback, cost tracking, and logging.
  - `prompting/`, `prompts/`, `context/` — Versioned prompts and token-budget context management.
  - `contracts/`, `tools/` — Structured Pydantic outputs and tool calling.
  - `agents/`, `operador_mcp/` — Hand-written ReAct / plan-and-execute agents, LangGraph workflows, multi-agent supervisor, and MCP server.
  - `knowledge/`, `memory/` — Manual RAG (ChromaDB + Gemini embeddings), hybrid search, GraphRAG (NetworkX), and short/long-term memory.
  - `evals/`, `tests/`, `labs/`, `scripts/`, `data/` — Evaluations, test suite, labs, helper scripts, and ticket datasets.
  - `.env` / `.env.example` — Local API keys (`GEMINI_API_KEY`, `GROQ_API_KEY`, etc.).

## Tech Stack & Developer Commands

All commands inside `Bootcamp_AI_Engineer_Codigofacilito_2nd_Gen/` use `uv` (Python >= 3.11):

```bash
cd Bootcamp_AI_Engineer_Codigofacilito_2nd_Gen
uv sync                         # Create/sync .venv from pyproject.toml & uv.lock
uv run main.py --demo           # Quick demo call against Gemini with ticket T-1043
uv run main.py "prompt..."      # Query using configured PRIMARY + FALLBACKS
tail -n 1 logs/llm_calls.jsonl  # Inspect structured LLM call observability logs
```

## Conventions & Gotchas

- **Repository boundary:** `ai-engineer/` is its own educational Git repo (notes in `aprendizaje/`, `GEMINI.md`, `AGENTS.md`, `README.md`). Nested task/course repos (such as `Bootcamp_AI_Engineer_Codigofacilito_2nd_Gen/`) are independent Git repositories ignored via `.gitignore` — whenever a new task repo is cloned inside `ai-engineer/`, add its folder to `.gitignore`.
- **Never read or expose secrets:** `Bootcamp_AI_Engineer_Codigofacilito_2nd_Gen/.env` contains live API keys and is gitignored inside the nested repo.
- **Plain-language explanations first:** The user found the instructor's jargon-heavy lectures confusing (e.g., jumping between prompt engineering, context engineering, and few-shot). Always explain new concepts with simple, concrete everyday analogies before diving into code or terminology.
- **Language:** Study notes and mentor explanations are written in Spanish.

## Learning Strategy, Roadmap & Current Progress

- **Study method (40% understand / 60% hands-on):** Watch recorded 2-hour sessions at 1.5x–1.75x skipping ~35–40 min of breaks/Q&A (~55 min core content), then spend 60% of study time running, breaking, and modifying code locally, closed with a 5-minute Feynman check.
- **Bootcamp structure (18 classes, 4 blocks) & key dates:**
  - **Block 1 (Classes 1–5):** Setup/stack, prompt & context engineering, Pydantic structured outputs + tool calling, agent patterns, tools → MCP.
  - **Block 2 (Classes 6–9):** RAG fundamentals, agentic RAG, GraphRAG *(optional for distinction)*, memory assembly.
  - **Block 3 (Classes 10–15):** Final project guidelines, LangGraph (state/checkpointing/durability), multi-agent + HITL, evals + golden dataset, non-deterministic testing/CI, guardrails/observability.
  - **Block 4 (Classes 16–18):** Fine-tuning BERT/SLMs *(optional for distinction)*, inference optimization, deployment.
  - **Deadlines:** Last live class **Dec 18, 2026**; Final Project submission **Jan 29, 2027**.
- **Final Project requirements (north star):** Build a custom-domain agent reusing class core (LLM client with retries/fallback, JSONL cost/latency logs, versioned prompts, Pydantic outputs), 3+ tools (≥1 idempotent write tool), RAG with source citations, LangGraph with checkpointing + HITL approval before write tools, 30+ case golden dataset + 2+ eval metrics, 20+ offline `pytest` tests + prompt-injection tests, p50/p95 latency & cost table, and Dockerized public API with `/health`.
- **Progress & next steps:**
  - **Completed (Class 1 / Week 1):** Cloned bootcamp repo, synced `.venv` via `uv sync` (Python 3.12, 127 packages), configured `GEMINI_API_KEY` (`FALLBACKS=[]` while Groq key is unset), verified `uv run main.py --demo`, studied `uv sync` vs `uv run`, `temperature`/`top_k`/`top_p`, and `core/` (`config.py`, `providers.py`, `llm_client.py`), documented in `aprendizaje/semana-01.md`.
  - **Up next:** Run the `temperature=0.0` vs `1.3` live experiment and inspect `logs/llm_calls.jsonl`, then move to **Class 2 (Prompt & Context Engineering)** and pick the custom domain for the Final Project.
