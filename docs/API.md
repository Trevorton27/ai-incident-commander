# API Documentation

Base URL: `http://localhost:8000`

## Endpoints

### `GET /health`

Health check endpoint.

**Response** `200 OK`

```json
{
  "status": "healthy",
  "model": "claude-sonnet-4-6",
  "version": "0.1.0"
}
```

---

### `POST /api/incidents`

Submit a new incident for Claude to analyze. Returns the incident with a validated structured assessment.

**Request Body**

```json
{
  "title": "Checkout latency spike",
  "affected_service": "payments-api",
  "description": "Checkout API latency increased approximately 400% within minutes of deploying payments-v2.31.",
  "symptoms": [
    "checkout requests timing out",
    "error rate increased",
    "customers unable to complete purchases"
  ],
  "environment": "production",
  "reported_severity": "SEV-2"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `title` | string | Yes | 1-200 characters |
| `affected_service` | string | Yes | 1-100 characters |
| `description` | string | Yes | 10-5000 characters |
| `symptoms` | string[] | Yes | At least 1 item |
| `environment` | string | Yes | 1-50 characters |
| `reported_severity` | string | No | User's severity estimate |

**Response** `201 Created`

```json
{
  "id": "a1b2c3d4e5f6",
  "title": "Checkout latency spike",
  "affected_service": "payments-api",
  "description": "...",
  "symptoms": ["..."],
  "environment": "production",
  "reported_severity": "SEV-2",
  "status": "investigating",
  "assessment": {
    "summary": "Checkout latency spike following deployment of payments-v2.31",
    "severity": "SEV-2",
    "affected_service": "payments-api",
    "observations": [
      "Latency increased approximately 400%",
      "Issue began within minutes of deployment"
    ],
    "hypotheses": [
      {
        "description": "Deployment introduced a performance regression",
        "evidence_for": ["Strong temporal correlation"],
        "evidence_against": ["No code-level evidence available"],
        "confidence": 0.7
      }
    ],
    "missing_information": [
      "Application logs",
      "Database metrics"
    ],
    "recommended_next_steps": [
      "Review deployment diff",
      "Check application logs"
    ],
    "confidence": 0.65
  },
  "created_at": "2026-08-14T12:00:00"
}
```

**Errors**

| Status | Meaning |
|--------|---------|
| 422 | Invalid request body |
| 401 | Invalid Anthropic API key |
| 429 | Anthropic rate limit exceeded |
| 502 | Claude API error or assessment validation failure |
| 504 | Claude API timeout |

---

### `GET /api/incidents/{incident_id}`

Retrieve a previously created incident.

**Response** `200 OK` — Same shape as POST response.

**Errors**

| Status | Meaning |
|--------|---------|
| 404 | Incident not found |

---

### `POST /api/incidents/{incident_id}/messages`

Send a follow-up message in an incident conversation. Claude receives the full conversation history for context.

**Request Body**

```json
{
  "message": "The deployment happened four minutes before latency increased."
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| `message` | string | Yes | 1-5000 characters |

**Response** `200 OK`

```json
{
  "role": "assistant",
  "content": "Thank you for that information. The four-minute gap between the deployment and the latency increase strengthens the temporal correlation..."
}
```

**Errors**

| Status | Meaning |
|--------|---------|
| 404 | Incident not found |
| 422 | Invalid message body |
| 401 | Invalid API key |
| 429 | Rate limit exceeded |
| 502 | Claude API error |

---

### `POST /api/incidents/stream`

Submit an incident and receive the analysis as a Server-Sent Event (SSE) stream.

**Request Body** — Same as `POST /api/incidents`.

**Response** `200 OK` with `Content-Type: text/event-stream`

#### Event Types

**`status`** — Investigation timeline updates

```
event: status
data: Incident received

event: status
data: Analyzing symptoms...
```

**`delta`** — Text fragments from Claude's streaming response

```
event: delta
data: Based on

event: delta
data:  the reported
```

**`assessment`** — Complete validated assessment (JSON)

```
event: assessment
data: {"summary":"...","severity":"SEV-2",...}
```

**`incident`** — Created incident ID

```
event: incident
data: {"id":"a1b2c3d4e5f6"}
```

**`error`** — Validation or processing error

```
event: error
data: Claude returned invalid JSON
```

#### Streaming Lifecycle

1. Client sends POST with incident data
2. Server responds with SSE stream
3. `status` events mark processing stages
4. `delta` events stream Claude's raw text output
5. After streaming completes, the full text is validated
6. `assessment` event sends the validated structured assessment
7. `incident` event sends the created incident ID
8. Stream closes

The frontend can display `status` events in the investigation timeline and parse the `assessment` event to render the structured display.
