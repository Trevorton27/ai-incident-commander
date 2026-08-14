# AI Incident Commander

An AI-assisted production incident investigation platform built with the Anthropic Claude API.

## What Is This?

AI Incident Commander helps engineering teams investigate production incidents. An operator submits an incident report, and Claude analyzes it to produce:

- A structured severity assessment
- Factual observations separated from hypotheses
- Confidence-rated hypotheses with evidence
- Missing information needed for investigation
- Recommended next steps

The operator can then provide additional information through a conversation interface, and Claude updates its reasoning accordingly.

## Why Does This Exist?

This project accompanies Anthropic's **Building with the Claude API** course. It's designed to be a portfolio-grade application that demonstrates real Claude API integration rather than disconnected exercises.

**Module 1** (current) establishes the core architecture and demonstrates foundational Claude API concepts.

## What Module 1 Demonstrates

- Anthropic client initialization and configuration
- Messages API requests (basic and streaming)
- System prompts for domain-specific behavior
- Multi-turn conversations with context retention
- Structured JSON outputs validated through Pydantic
- Temperature and model configuration
- Error handling for API failures
- Clean separation of API integration from business logic

## Architecture

```mermaid
graph TD
    A[Next.js Frontend] -->|HTTP / SSE| B[FastAPI Backend]
    B -->|Anthropic SDK| C[Claude API]

    subgraph Frontend
        A --> D[Incident Form]
        A --> E[Assessment Display]
        A --> F[Conversation Panel]
        A --> G[Investigation Timeline]
    end

    subgraph Backend
        B --> H[API Routes]
        H --> I[IncidentAnalysisService]
        I --> J[ClaudeClient]
        J --> C
        I --> K[ConversationService]
    end
```

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js, TypeScript, React, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| AI | Anthropic Claude API (Python SDK) |
| Testing | pytest, Ruff, mypy |

## Prerequisites

- Python 3.12+
- Node.js 18+
- An [Anthropic API key](https://console.anthropic.com/)

## Installation

### 1. Clone and configure

```bash
cd incident-commander
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Backend

```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 3. Frontend

```bash
cd apps/web
npm install
```

## Running

Start both services (in separate terminals):

```bash
# Terminal 1: Backend
cd apps/api
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd apps/web
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Testing

```bash
cd apps/api
source .venv/bin/activate
pytest -v
ruff check .
mypy app/
```

## Repository Structure

```
incident-commander/
├── apps/
│   ├── api/                    # FastAPI backend
│   │   ├── app/
│   │   │   ├── api/routes.py   # HTTP endpoints
│   │   │   ├── core/
│   │   │   │   ├── config.py   # Environment configuration
│   │   │   │   ├── logging.py  # Structured logging
│   │   │   │   └── prompts.py  # Claude system prompts
│   │   │   ├── schemas/
│   │   │   │   └── incident.py # Pydantic models
│   │   │   ├── services/
│   │   │   │   ├── claude_client.py        # Anthropic SDK wrapper
│   │   │   │   ├── conversation.py         # Multi-turn history
│   │   │   │   └── incident_analysis.py    # Analysis orchestration
│   │   │   └── main.py         # FastAPI app entry point
│   │   ├── tests/
│   │   └── pyproject.toml
│   │
│   └── web/                    # Next.js frontend
│       └── src/
│           ├── app/            # App Router pages
│           ├── components/     # React components
│           ├── lib/api.ts      # Backend API client
│           └── types/          # TypeScript types
│
├── docs/                       # Project documentation
├── CLAUDE.md                   # Claude Code instructions
├── .env.example
└── .gitignore
```

## Current Limitations

- In-memory storage only (incidents lost on restart)
- No authentication
- No persistent conversation history
- No access to real logs, metrics, or infrastructure
- Single-user (no concurrent incident management)

## Roadmap

| Module | Focus |
|--------|-------|
| **1** (current) | Claude API Foundations |
| 2 | Prompt Engineering & Evaluation |
| 3 | Tool Use & Function Calling |
| 4 | MCP Integration |
| 5 | RAG & Knowledge Base |
| 6 | Agentic Workflows |
| 7 | Production Deployment |
