# Architecture

## System Overview

AI Incident Commander uses a three-tier architecture:

```mermaid
graph LR
    User[Operator] --> FE[Next.js Frontend :3000]
    FE -->|HTTP POST / SSE| BE[FastAPI Backend :8000]
    BE -->|Anthropic SDK| Claude[Claude API]
```

## Major Components

### Frontend (`apps/web/`)

Next.js application using the App Router with TypeScript and Tailwind CSS.

- **IncidentForm**: Collects incident details from the operator
- **IncidentHeader**: Displays severity, status, and service info
- **Timeline**: Shows investigation progress events
- **Assessment**: Renders the structured assessment (observations, hypotheses, missing info, next steps)
- **Conversation**: Multi-turn chat panel for follow-up investigation

All interactive components are client components (`"use client"`). The API client (`lib/api.ts`) handles both standard requests and SSE streaming.

### Backend (`apps/api/`)

FastAPI application with a layered service architecture:

```mermaid
graph TD
    Routes[API Routes] --> IAS[IncidentAnalysisService]
    IAS --> CC[ClaudeClient]
    IAS --> CS[ConversationService]
    CC --> SDK[Anthropic Python SDK]
    SDK --> API[Claude API]
```

**API Routes** (`app/api/routes.py`): Thin HTTP handlers. Parse requests, format responses, handle errors. No Claude API logic here.

**IncidentAnalysisService** (`app/services/incident_analysis.py`): Orchestrates analysis. Builds prompts from incident data, calls ClaudeClient, validates structured output through Pydantic.

**ClaudeClient** (`app/services/claude_client.py`): Thin wrapper around the Anthropic SDK. Handles basic and streaming message creation. Intentionally minimal — the SDK is visible.

**ConversationService** (`app/services/conversation.py`): Manages per-incident conversation history in memory. Provides message history in the format expected by the Messages API.

### Configuration & Prompts

**Settings** (`app/core/config.py`): Pydantic Settings model loading from environment variables. Validates required config at startup.

**Prompts** (`app/core/prompts.py`): System prompts stored separately from route code. Defines Claude's role and constraints.

## Request Lifecycle

### Incident Submission (non-streaming)

```mermaid
sequenceDiagram
    participant U as Frontend
    participant R as Routes
    participant S as IncidentAnalysisService
    participant C as ClaudeClient
    participant A as Claude API

    U->>R: POST /api/incidents
    R->>S: analyze_incident(data)
    S->>S: Build prompt from incident
    S->>C: create_message(system, messages)
    C->>A: messages.create()
    A-->>C: Response with JSON
    C-->>S: Response text
    S->>S: Parse JSON, validate with Pydantic
    S-->>R: IncidentAssessment
    R->>R: Store incident in memory
    R-->>U: 201 Created + incident data
```

### Streaming Lifecycle

```mermaid
sequenceDiagram
    participant U as Frontend
    participant R as Routes
    participant S as IncidentAnalysisService
    participant C as ClaudeClient
    participant A as Claude API

    U->>R: POST /api/incidents/stream
    R->>S: stream_analysis(data)
    S-->>R: status: "Incident received"
    S->>C: stream_message(system, messages)
    C->>A: messages.stream()
    loop Text deltas
        A-->>C: text delta
        C-->>S: delta text
        S-->>R: delta event
        R-->>U: SSE: event=delta
    end
    S->>S: Validate full response
    S-->>R: assessment event
    R-->>U: SSE: event=assessment (validated JSON)
    R-->>U: SSE: event=incident (ID)
```

### Conversation Lifecycle

```mermaid
sequenceDiagram
    participant U as Frontend
    participant R as Routes
    participant S as IncidentAnalysisService
    participant CS as ConversationService
    participant C as ClaudeClient

    U->>R: POST /api/incidents/{id}/messages
    R->>S: send_message(id, message)
    S->>CS: add_user_message(id, message)
    S->>CS: get_history(id)
    CS-->>S: Full message history
    S->>C: create_message(system, history)
    Note over S,C: Full history sent for multi-turn context
    C-->>S: Response text
    S->>CS: add_assistant_message(id, response)
    S-->>R: Response text
    R-->>U: MessageResponse
```

## Claude API Boundary

The ClaudeClient is the sole point of contact with the Anthropic API:
- No other service imports `anthropic` directly
- All API configuration (model, temperature, max_tokens) flows through this client
- Errors from the API propagate up and are handled at the route level

## Why FastAPI?

- Native async support matches Claude's streaming API
- Pydantic integration for input validation and structured output parsing
- Automatic OpenAPI documentation
- Simple enough that the Claude API integration remains visible

## Why Next.js?

- React-based with strong TypeScript support
- App Router provides clean page/layout organization
- Tailwind CSS for rapid UI development
- SSE-compatible fetch API for streaming

## Future Extension Points

These are architectural touchpoints where later modules will connect:

```mermaid
graph TD
    subgraph "Module 1 (Current)"
        Routes --> IncidentAnalysis
        IncidentAnalysis --> ClaudeClient
        ClaudeClient --> Claude
    end

    subgraph "Module 3: Tool Use"
        ClaudeClient -.-> ToolRouter[Tool Router]
        ToolRouter -.-> LogSearch[Log Search Tool]
        ToolRouter -.-> MetricsQuery[Metrics Tool]
        ToolRouter -.-> DeployInfo[Deployment Tool]
    end

    subgraph "Module 4: MCP"
        ToolRouter -.-> MCP[MCP Server]
        MCP -.-> Logs[Log Provider]
        MCP -.-> Metrics[Metrics Provider]
        MCP -.-> Deploys[Deploy Provider]
    end

    subgraph "Module 5: RAG"
        IncidentAnalysis -.-> RAG[RAG Service]
        RAG -.-> VectorDB[Vector Database]
        VectorDB -.-> Runbooks[Runbooks]
        VectorDB -.-> History[Historical Incidents]
    end

    subgraph "Module 6: Agentic"
        IncidentAnalysis -.-> Agent[Agent Loop]
        Agent -.-> ToolRouter
        Agent -.-> RAG
    end
```

The current service boundaries are designed so these integrations can be added without rewriting Module 1's core architecture.
