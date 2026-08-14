# Development Guide

## Prerequisites

- Python 3.12+ (`python3 --version`)
- Node.js 18+ (`node --version`)
- An [Anthropic API key](https://console.anthropic.com/)

## Environment Setup

### 1. Create `.env`

```bash
cp .env.example .env
```

Edit `.env` and set your `ANTHROPIC_API_KEY`.

### 2. Python Backend

```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 3. Node Frontend

```bash
cd apps/web
npm install
```

## Running Services

### Backend

```bash
cd apps/api
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

Auto-generated API docs: `http://localhost:8000/docs`

### Frontend

```bash
cd apps/web
npm run dev
```

The UI will be available at `http://localhost:3000`.

## Useful Commands

### Backend

| Command | Purpose |
|---------|---------|
| `pytest` | Run all tests |
| `pytest -v` | Run tests with verbose output |
| `pytest tests/test_schemas.py` | Run specific test file |
| `pytest -k "test_valid"` | Run tests matching pattern |
| `ruff check .` | Lint Python code |
| `ruff format .` | Format Python code |
| `ruff check --fix .` | Auto-fix lint issues |
| `mypy app/` | Run type checker |

### Frontend

| Command | Purpose |
|---------|---------|
| `npm run dev` | Development server |
| `npm run build` | Production build |
| `npm run lint` | ESLint check |

## Debugging

### Backend not starting?

1. Check that `.env` exists and `ANTHROPIC_API_KEY` is set
2. Ensure you're in the virtual environment: `which python` should show `.venv/bin/python`
3. Check the port isn't in use: `lsof -i :8000`

### Frontend can't reach backend?

1. Verify backend is running at `http://localhost:8000`
2. Check `NEXT_PUBLIC_API_URL` in `.env` matches the backend URL
3. CORS is configured for `http://localhost:3000` by default

### Claude API errors?

- **401**: Invalid API key — check `ANTHROPIC_API_KEY`
- **429**: Rate limit — wait and retry
- **504**: Timeout — the model may be overloaded

### Structured output validation failing?

Check the backend logs. The `incident_analysis` logger outputs the raw response and validation errors. Claude occasionally wraps JSON in markdown fences — the parser handles this, but unusual formatting may slip through.

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | Yes | — | Your Anthropic API key |
| `ANTHROPIC_MODEL` | No | `claude-sonnet-4-6` | Claude model to use |
| `API_PORT` | No | `8000` | Backend port |
| `NEXT_PUBLIC_API_URL` | No | `http://localhost:8000` | Backend URL for frontend |
| `LOG_LEVEL` | No | `INFO` | Python logging level |

## Local API Documentation

When the backend is running, visit:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`
