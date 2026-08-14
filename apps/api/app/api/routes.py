"""API route handlers for incident management.

Routes are thin — they handle HTTP concerns (request parsing,
response formatting, SSE streaming) and delegate business logic
to the IncidentAnalysisService.
"""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator

from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse

from app.schemas.incident import (
    Incident,
    IncidentAssessment,
    IncidentCreate,
    IncidentResponse,
    IncidentStatus,
    MessageRequest,
    MessageResponse,
)
from app.services.incident_analysis import IncidentAnalysisService

router = APIRouter()

# In-memory incident store for Module 1
_incidents: dict[str, dict] = {}

# These will be injected by main.py at startup
_analysis_service: IncidentAnalysisService | None = None


def set_analysis_service(service: IncidentAnalysisService) -> None:
    global _analysis_service
    _analysis_service = service


def _get_service() -> IncidentAnalysisService:
    if _analysis_service is None:
        raise HTTPException(status_code=503, detail="Analysis service not initialized")
    return _analysis_service


def _handle_claude_error(e: Exception) -> None:
    """Convert Anthropic SDK exceptions to appropriate HTTP errors."""
    error_type = type(e).__name__
    if "AuthenticationError" in error_type:
        raise HTTPException(status_code=401, detail="Invalid Anthropic API key") from e
    if "RateLimitError" in error_type:
        raise HTTPException(status_code=429, detail="Anthropic rate limit exceeded") from e
    if "APITimeoutError" in error_type or "Timeout" in error_type:
        raise HTTPException(status_code=504, detail="Claude API request timed out") from e
    raise HTTPException(status_code=502, detail=f"Claude API error: {error_type}") from e


@router.post("/api/incidents", response_model=IncidentResponse, status_code=201)
async def create_incident(incident_in: IncidentCreate) -> IncidentResponse:
    """Submit a new incident for Claude to assess."""
    service = _get_service()

    incident = Incident(
        title=incident_in.title,
        affected_service=incident_in.affected_service,
        description=incident_in.description,
        symptoms=incident_in.symptoms,
        environment=incident_in.environment,
        reported_severity=incident_in.reported_severity,
        status=IncidentStatus.INVESTIGATING,
    )

    try:
        assessment = await service.analyze_incident(incident_in)
        incident.assessment = assessment
    except ValueError as e:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to generate incident assessment: {e}",
        ) from e
    except Exception as e:
        _handle_claude_error(e)

    _incidents[incident.id] = incident.model_dump()

    # Initialize conversation with the incident context and assessment
    incident_description = (
        f"Incident: {incident.title}\n"
        f"Service: {incident.affected_service}\n"
        f"Environment: {incident.environment}\n"
        f"Description: {incident.description}\n"
        f"Symptoms: {', '.join(incident.symptoms)}"
    )
    service._conversations.initialize_with_assessment(
        incident.id, incident_description, assessment.model_dump_json()
    )

    return IncidentResponse(**incident.model_dump())


@router.get("/api/incidents/{incident_id}", response_model=IncidentResponse)
async def get_incident(incident_id: str) -> IncidentResponse:
    """Retrieve an incident by ID."""
    if incident_id not in _incidents:
        raise HTTPException(status_code=404, detail="Incident not found")
    return IncidentResponse(**_incidents[incident_id])


@router.post("/api/incidents/{incident_id}/messages", response_model=MessageResponse)
async def send_message(incident_id: str, request: MessageRequest) -> MessageResponse:
    """Send a follow-up message in an incident conversation."""
    if incident_id not in _incidents:
        raise HTTPException(status_code=404, detail="Incident not found")

    service = _get_service()
    incident_data = _incidents[incident_id]

    incident_context = (
        f"Incident: {incident_data['title']}\nService: {incident_data['affected_service']}"
    )

    try:
        response = await service.send_message(incident_id, request.message, incident_context)
    except Exception as e:
        _handle_claude_error(e)

    return MessageResponse(content=response)


@router.post("/api/incidents/stream")
async def create_incident_stream(incident_in: IncidentCreate) -> EventSourceResponse:
    """Submit an incident and receive the analysis as a server-sent event stream."""
    service = _get_service()

    incident = Incident(
        title=incident_in.title,
        affected_service=incident_in.affected_service,
        description=incident_in.description,
        symptoms=incident_in.symptoms,
        environment=incident_in.environment,
        reported_severity=incident_in.reported_severity,
        status=IncidentStatus.INVESTIGATING,
    )

    async def event_generator() -> AsyncGenerator[dict[str, str], None]:
        assessment = None

        async for event_type, data in service.stream_analysis(incident_in):
            yield {"event": event_type, "data": data}

            if event_type == "assessment":
                assessment = IncidentAssessment.model_validate_json(data)

        if assessment:
            incident.assessment = assessment
            _incidents[incident.id] = incident.model_dump()

            incident_description = (
                f"Incident: {incident.title}\n"
                f"Service: {incident.affected_service}\n"
                f"Environment: {incident.environment}\n"
                f"Description: {incident.description}\n"
                f"Symptoms: {', '.join(incident.symptoms)}"
            )
            service._conversations.initialize_with_assessment(
                incident.id, incident_description, assessment.model_dump_json()
            )

            yield {
                "event": "incident",
                "data": json.dumps({"id": incident.id}),
            }

    return EventSourceResponse(event_generator())
