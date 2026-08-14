# Architecture Decision Records

## ADR-001 — Python/FastAPI for AI Backend

**Context:** The backend needs to integrate with the Anthropic Python SDK, handle streaming responses, and validate structured data.

**Decision:** Use Python with FastAPI.

**Rationale:**
- Anthropic's Python SDK is the most mature and well-documented
- FastAPI's native async support maps well to streaming API responses
- Pydantic (built into FastAPI) provides validation for both user input and model-generated structured output
- The course teaches Claude API concepts through Python

**Consequences:**
- Python async ecosystem is used throughout the backend
- Two language runtimes are needed (Python + Node)
- Type safety is not as strong as TypeScript end-to-end

---

## ADR-002 — Direct Anthropic SDK Instead of LangChain

**Context:** Frameworks like LangChain abstract away API details. The course requires understanding how the Claude API works directly.

**Decision:** Use the native Anthropic Python SDK without orchestration frameworks.

**Rationale:**
- The primary goal is learning Claude API concepts
- Direct SDK usage makes the API lifecycle visible
- Fewer dependencies and less abstraction to debug
- The thin ClaudeClient wrapper provides just enough structure without hiding the SDK

**Consequences:**
- Some patterns (e.g., conversation management) are implemented manually
- If an orchestration framework is needed later, it can wrap the existing ClaudeClient
- Code is more verbose but more educational

---

## ADR-003 — Next.js Frontend Separated from AI Backend

**Context:** The UI could be a simple HTML page, a React SPA, or a full Next.js application.

**Decision:** Use Next.js with TypeScript and Tailwind CSS as a separate frontend application.

**Rationale:**
- Realistic architecture — production AI applications typically separate frontend from AI backend
- TypeScript provides type safety for API responses
- Tailwind enables rapid UI development for the operations dashboard
- Next.js App Router provides modern React patterns
- SSE support for streaming Claude responses

**Consequences:**
- Two services to run during development
- CORS configuration needed between frontend and backend
- Shared types must be maintained in both languages

---

## ADR-004 — In-Memory Persistence for Module 1

**Context:** Incidents and conversations need to be stored somewhere. A database adds complexity.

**Decision:** Use in-memory dictionaries for Module 1. No database.

**Rationale:**
- Module 1 focuses on Claude API concepts, not data persistence
- In-memory storage is simple and eliminates infrastructure setup
- The ConversationService interface is designed for future replacement
- Adding a database is a later module concern

**Consequences:**
- All data is lost when the server restarts
- No concurrent access safety (acceptable for single-user Module 1)
- The service interface must be clean enough to swap storage later

---

## ADR-005 — Pydantic Validation for Model-Generated Data

**Context:** Claude returns JSON that must match our expected schema. Raw string parsing is brittle.

**Decision:** All model-generated structured data passes through Pydantic model validation before reaching the frontend.

**Rationale:**
- Pydantic catches type errors, missing fields, and constraint violations
- Validation errors produce clear, debuggable messages
- The same models serve as API response schemas
- Confidence values are constrained to [0.0, 1.0] at the schema level

**Consequences:**
- If Claude's output doesn't match the schema, the request fails gracefully with a clear error
- The system prompt must instruct Claude to produce the exact expected format
- Edge cases (markdown fences around JSON) need handling in the parser

---

## ADR-006 — SSE for Streaming Instead of WebSockets

**Context:** Streaming Claude responses to the frontend requires a real-time communication mechanism.

**Decision:** Use Server-Sent Events (SSE) via `sse-starlette`.

**Rationale:**
- SSE is simpler than WebSockets for unidirectional server-to-client streaming
- Works with standard HTTP — no protocol upgrade needed
- `sse-starlette` integrates cleanly with FastAPI's async generators
- The browser's EventSource API / fetch API handles SSE natively
- Sufficient for Module 1's streaming needs

**Consequences:**
- Unidirectional only (server to client) — conversation messages use regular POST
- Some proxies may buffer SSE; this is acceptable for local development
- If bidirectional streaming is needed later, WebSockets can be added alongside SSE
