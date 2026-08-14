"""Incident analysis service orchestrating Claude API calls.

This service sits between the route handlers and the ClaudeClient.
It handles:
- Building prompts from incident data
- Parsing and validating structured assessments
- Managing the conversation flow for follow-up messages

Architecture:
    route handler -> IncidentAnalysisService -> ClaudeClient -> Anthropic SDK
"""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator

from pydantic import ValidationError

from app.core.logging import get_logger
from app.core.prompts import (
    INCIDENT_COMMANDER_SYSTEM_PROMPT,
    STRUCTURED_ASSESSMENT_INSTRUCTION,
)
from app.schemas.incident import IncidentAssessment, IncidentCreate
from app.services.claude_client import ClaudeClient
from app.services.conversation import ConversationService

logger = get_logger("incident_analysis")


class IncidentAnalysisService:
    """Coordinates incident analysis using Claude."""

    def __init__(
        self, claude_client: ClaudeClient, conversation_service: ConversationService
    ) -> None:
        self._claude = claude_client
        self._conversations = conversation_service

    def _build_incident_prompt(self, incident: IncidentCreate) -> str:
        """Format incident data into a clear prompt for Claude."""
        symptoms_text = "\n".join(f"  - {s}" for s in incident.symptoms)
        severity_text = incident.reported_severity or "Not specified by reporter"

        return (
            f"## Incident Report\n\n"
            f"**Title:** {incident.title}\n"
            f"**Affected Service:** {incident.affected_service}\n"
            f"**Environment:** {incident.environment}\n"
            f"**Reporter-Estimated Severity:** {severity_text}\n\n"
            f"**Description:**\n{incident.description}\n\n"
            f"**Observed Symptoms:**\n{symptoms_text}\n\n"
            f"{STRUCTURED_ASSESSMENT_INSTRUCTION}"
        )

    async def analyze_incident(self, incident: IncidentCreate) -> IncidentAssessment:
        """Generate a structured assessment for a new incident.

        Sends the incident to Claude with the system prompt and
        structured output instruction, then validates the JSON
        response through the IncidentAssessment Pydantic model.
        """
        prompt = self._build_incident_prompt(incident)

        logger.info("Requesting incident assessment for: %s", incident.title)

        response_text = await self._claude.create_message(
            system=INCIDENT_COMMANDER_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
            # Low temperature for consistent, focused incident analysis
            temperature=0.0,
        )

        return self._parse_assessment(response_text)

    async def stream_analysis(
        self, incident: IncidentCreate
    ) -> AsyncGenerator[tuple[str, str], None]:
        """Stream the incident analysis, yielding (event_type, data) tuples.

        Produces a sequence of server-sent events:
        1. Status updates as processing stages complete
        2. The final validated assessment as JSON

        The streaming here serves dual purposes:
        - Real model output is streamed for the conversation
        - Status events provide UI timeline updates
        """
        prompt = self._build_incident_prompt(incident)

        yield ("status", "Incident received")
        yield ("status", "Analyzing symptoms...")

        # Collect the full streamed response for validation
        full_response = ""
        async for delta in self._claude.stream_message(
            system=INCIDENT_COMMANDER_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        ):
            full_response += delta
            yield ("delta", delta)

        yield ("status", "Validating assessment...")

        try:
            assessment = self._parse_assessment(full_response)
            yield ("assessment", assessment.model_dump_json())
            yield ("status", "Initial assessment complete")
        except ValueError as e:
            logger.error("Assessment validation failed during stream: %s", e)
            yield ("error", str(e))

    async def send_message(self, incident_id: str, message: str, incident_context: str) -> str:
        """Send a follow-up message in an incident conversation.

        Retrieves the full conversation history and sends it to Claude
        so the model has context from all previous exchanges.
        Multi-turn conversation is achieved by passing the complete
        message history to the Messages API each time.
        """
        self._conversations.add_user_message(incident_id, message)

        # Get full conversation history for multi-turn context
        history = self._conversations.get_history(incident_id)

        logger.info(
            "Sending follow-up message: incident=%s, history_length=%d",
            incident_id,
            len(history),
        )

        response = await self._claude.create_message(
            system=INCIDENT_COMMANDER_SYSTEM_PROMPT,
            messages=history,
            # Slightly higher temperature for conversational follow-ups
            temperature=0.2,
        )

        self._conversations.add_assistant_message(incident_id, response)
        return response

    def _parse_assessment(self, response_text: str) -> IncidentAssessment:
        """Parse and validate Claude's JSON response into an IncidentAssessment.

        This is where structured output validation happens. The raw model
        output is parsed as JSON, then validated through Pydantic.
        If either step fails, a clear error is raised with debugging info.
        """
        # Strip markdown code fences if Claude included them despite instructions
        cleaned = response_text.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Remove first line (```json) and last line (```)
            lines = [line for line in lines[1:] if line.strip() != "```"]
            cleaned = "\n".join(lines)

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.error(
                "Failed to parse assessment JSON: %s\nRaw response (first 500 chars): %s",
                e,
                response_text[:500],
            )
            raise ValueError(f"Claude returned invalid JSON. Parse error: {e}") from e

        try:
            assessment = IncidentAssessment.model_validate(data)
        except ValidationError as e:
            logger.error(
                "Assessment validation failed: %s\nParsed data: %s",
                e,
                json.dumps(data, indent=2)[:1000],
            )
            raise ValueError(f"Claude's response did not match the expected schema: {e}") from e

        logger.info(
            "Assessment validated: severity=%s, confidence=%.2f, hypotheses=%d",
            assessment.severity,
            assessment.confidence,
            len(assessment.hypotheses),
        )
        return assessment
