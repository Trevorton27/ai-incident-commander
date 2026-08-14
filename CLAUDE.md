# AI Incident Commander — Claude Code Instructions

## Project Purpose

AI Incident Commander is an AI-assisted production incident investigation platform.
Users submit incidents (e.g., "checkout latency spiked 400% after deployment"), and
Claude analyzes the situation, produces structured assessments, and supports
ongoing investigation through multi-turn conversation.

The project accompanies Anthropic's **Building with the Claude API** course. Each module
adds capabilities while reinforcing specific Claude API concepts.

## Current Phase

**Current implementation phase: Module 1 — Claude API Foundations.**

Do not implement features scheduled for later modules unless explicitly requested.

## Architecture

```
Next.js frontend (apps/web/)
        ↓ HTTP / SSE
FastAPI backend (apps/api/)
        ↓
Anthropic Claude API
```

- Frontend: Next.js, TypeScript, Tailwind CSS, App Router
- Backend: Python, FastAPI, Pydantic, Anthropic SDK
- No database, no external services beyond Anthropic

## Development Commands

### Backend (from `apps/api/`)

```bash
# Setup
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Run
uvicorn app.main:app --reload --port 8000

# Test
pytest

# Lint
ruff check .

# Format
ruff format .

# Type check
mypy app/
```

### Frontend (from `apps/web/`)

```bash
npm install
npm run dev          # Dev server on port 3000
npm run build        # Production build
npm run lint         # ESLint
```

## Coding Conventions

### Python
- Type hints on all function signatures
- Pydantic models for all API boundaries
- Async handlers and services
- Service layer between routes and Claude client
- pytest with mocked Claude responses
- Ruff for linting and formatting

### TypeScript
- Strict TypeScript, no `any`
- Shared types in `src/types/`
- API client in `src/lib/api.ts`
- Client components use `"use client"` directive
- Component files are PascalCase

## AI Architecture Rules

- Use the native Anthropic SDK — no LangChain, LangGraph, or other orchestration frameworks
- Do not expose chain-of-thought to users
- Validate all structured model outputs through Pydantic before returning
- System prompts live in `app/core/prompts.py`, separate from route handlers
- Never hard-code API keys — use environment variables
- Prefer deterministic application logic when an LLM is unnecessary
- Temperature 0.0 for structured analysis, slightly higher for conversation

## Testing Requirements

Before considering a task complete:
- All existing tests pass (`pytest`)
- New features have corresponding tests
- Mocked Claude responses for unit tests — no real API calls
- Pydantic validation tested for both valid and invalid inputs
- Lint passes (`ruff check .`)

## Documentation Expectations

Update relevant docs when architecture, commands, API behavior, or decisions change:
- `docs/ARCHITECTURE.md` for structural changes
- `docs/API.md` for endpoint changes
- `docs/DECISIONS.md` for new architectural decisions
- `docs/MODULE_1.md` for learning objective mapping

## Scope Boundaries — Intentionally Deferred

Do NOT implement these (they are planned for later modules):
- Tool calling / function calling
- MCP (Model Context Protocol)
- RAG / vector databases
- Autonomous agents
- Computer use
- Production authentication
- Persistent incident storage (database)
- Redis, queues, Celery, Kubernetes
- LangChain, LangGraph, or agent frameworks
