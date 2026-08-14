# Module 1 — Claude API Foundations

## Learning Objectives

By completing Module 1, you should understand how to:

1. Initialize and configure the Anthropic Python SDK client
2. Make basic Messages API requests
3. Configure model parameters (model, temperature, max_tokens)
4. Write effective system prompts
5. Construct user messages
6. Build multi-turn conversations
7. Stream responses using the SDK's streaming interface
8. Extract and validate structured JSON outputs
9. Handle API errors gracefully
10. Separate API integration from business logic

## Concepts Demonstrated

### Anthropic Client Initialization

**Where implemented:** `apps/api/app/services/claude_client.py:34-40`

The `ClaudeClient.__init__` method creates both sync and async Anthropic clients, passing the API key explicitly to make the dependency visible.

### Messages API (Basic Request)

**Where implemented:** `apps/api/app/services/claude_client.py:42-73`

`ClaudeClient.create_message()` demonstrates a standard `messages.create()` call with system prompt, messages array, temperature, and max_tokens.

### Messages API (Streaming)

**Where implemented:** `apps/api/app/services/claude_client.py:75-100`

`ClaudeClient.stream_message()` uses the SDK's `messages.stream()` context manager and `text_stream` async iterator to yield text deltas as they arrive.

### System Prompts

**Where implemented:** `apps/api/app/core/prompts.py`

The system prompt defines Claude's role as an incident investigator with explicit reasoning standards and constraints. It is stored separately from route handlers and imported by the analysis service.

### User Messages

**Where implemented:** `apps/api/app/services/incident_analysis.py:44-60`

`_build_incident_prompt()` formats incident data into a structured user message that Claude can analyze.

### Multi-turn Conversations

**Where implemented:** `apps/api/app/services/conversation.py`

`ConversationService` maintains per-incident message history. When a follow-up message is sent, the full history is passed to the Messages API so Claude retains context.

**Where used:** `apps/api/app/services/incident_analysis.py:105-130`

`send_message()` retrieves the full conversation history and passes it as the `messages` parameter.

### Streaming Responses

**Where implemented:**
- Backend: `apps/api/app/services/incident_analysis.py:69-100` (stream_analysis)
- Backend: `apps/api/app/api/routes.py` (SSE endpoint using EventSourceResponse)
- Frontend: `apps/web/src/lib/api.ts` (streamIncidentAnalysis with SSE parsing)
- Frontend: `apps/web/src/components/Timeline.tsx` (displaying streamed status events)

### Model Configuration

**Where implemented:** `apps/api/app/core/config.py`

`Settings` loads `ANTHROPIC_MODEL` from environment variables. The model is passed to every SDK call through `ClaudeClient`.

### Structured Outputs / JSON Validation

**Where implemented:** `apps/api/app/services/incident_analysis.py:132-170`

`_parse_assessment()` parses Claude's JSON response and validates it through the `IncidentAssessment` Pydantic model. Invalid JSON or schema mismatches produce clear error messages.

**Schema defined:** `apps/api/app/schemas/incident.py`

### Temperature Configuration

**Where implemented:** `apps/api/app/services/incident_analysis.py:65,125`

Temperature 0.0 for structured analysis (consistency), 0.2 for conversational follow-ups.

### Error Handling

**Where implemented:** `apps/api/app/api/routes.py`

Route handlers catch specific Anthropic error types (AuthenticationError, RateLimitError, APITimeoutError) and return appropriate HTTP status codes.

### Separation of Concerns

**Architecture:**

```
routes.py          → HTTP concerns only
incident_analysis.py → Business logic and prompt construction
claude_client.py   → SDK interaction only
prompts.py         → Prompt content only
config.py          → Configuration only
```

## Exercises

1. **Change the model**: Modify `ANTHROPIC_MODEL` in `.env` to use a different Claude model. Observe how the assessment quality and speed change.

2. **Adjust temperature**: In `incident_analysis.py`, try temperature 0.5 for the initial assessment. Compare multiple runs — is the output less consistent?

3. **Extend the schema**: Add a `root_cause_candidates` field to `IncidentAssessment`. Update the system prompt to populate it. Verify validation still works.

4. **Break the validation**: Temporarily modify the system prompt to ask Claude to return a severity of "CRITICAL" instead of "SEV-1". Observe how Pydantic validation catches this.

5. **Inspect the conversation**: After a multi-turn exchange, log the full `messages` array being sent to Claude. Notice how the complete history is included each time.

## Verification Checklist

- [ ] Backend starts without errors: `uvicorn app.main:app --reload`
- [ ] Health endpoint responds: `curl http://localhost:8000/health`
- [ ] Frontend builds: `npm run build`
- [ ] Frontend dev server starts: `npm run dev`
- [ ] Incident can be submitted through the UI
- [ ] Claude returns a structured assessment
- [ ] Assessment displays in the UI with observations, hypotheses, evidence
- [ ] Streaming mode shows timeline events
- [ ] Follow-up messages work in the conversation panel
- [ ] Tests pass: `pytest -v`
- [ ] Lint passes: `ruff check .`
- [ ] No API keys in committed code

## What Intentionally Remains Unimplemented

| Feature | Planned Module |
|---------|---------------|
| Tool calling / function calling | Module 3 |
| MCP integration | Module 4 |
| RAG / vector search | Module 5 |
| Autonomous agent loops | Module 6 |
| Persistent storage (database) | Module 2+ |
| Authentication | Module 7 |
| Prompt evaluation framework | Module 2 |
| Real log/metric access | Module 3-4 |
