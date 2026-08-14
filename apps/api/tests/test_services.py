"""Tests for service layer with mocked Claude responses.

These tests verify incident analysis, conversation management,
and structured output parsing WITHOUT calling the Anthropic API.
"""

import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.config import Settings
from app.schemas.incident import IncidentAssessment, IncidentCreate
from app.services.claude_client import ClaudeClient
from app.services.conversation import ConversationService
from app.services.incident_analysis import IncidentAnalysisService

SAMPLE_INCIDENT = IncidentCreate(
    title="Checkout latency spike",
    affected_service="payments-api",
    description=(
        "Checkout API latency increased approximately 400% "
        "within minutes of deploying payments-v2.31."
    ),
    symptoms=[
        "checkout requests timing out",
        "error rate increased",
        "customers unable to complete purchases",
    ],
    environment="production",
)

VALID_ASSESSMENT_JSON = json.dumps(
    {
        "summary": "Checkout latency spike following deployment of payments-v2.31",
        "severity": "SEV-2",
        "affected_service": "payments-api",
        "observations": [
            "Latency increased approximately 400%",
            "Issue began within minutes of deployment payments-v2.31",
            "Checkout requests are timing out",
            "Error rate has increased",
        ],
        "hypotheses": [
            {
                "description": "Deployment payments-v2.31 introduced a performance regression",
                "evidence_for": [
                    "Strong temporal correlation between deployment and latency spike"
                ],
                "evidence_against": ["No direct code-level evidence available yet"],
                "confidence": 0.7,
            },
            {
                "description": "Underlying infrastructure issue coincided with deployment",
                "evidence_for": ["Timing could be coincidental"],
                "evidence_against": ["No infrastructure changes reported"],
                "confidence": 0.2,
            },
        ],
        "missing_information": [
            "Application logs from payments-api",
            "Database query performance metrics",
            "Deployment diff for payments-v2.31",
            "Infrastructure health metrics",
        ],
        "recommended_next_steps": [
            "Review the deployment diff for payments-v2.31",
            "Check application logs for errors or slow queries",
            "Compare database metrics before and after deployment",
            "Consider rolling back payments-v2.31 if impact is severe",
        ],
        "confidence": 0.65,
    }
)


class TestClaudeClient:
    def test_missing_api_key_raises(self):
        settings = Settings(anthropic_api_key="")
        with pytest.raises(ValueError, match="ANTHROPIC_API_KEY is required"):
            ClaudeClient(settings)


class TestConversationService:
    def test_empty_history(self):
        svc = ConversationService()
        assert svc.get_history("unknown") == []

    def test_add_messages(self):
        svc = ConversationService()
        svc.add_user_message("inc-1", "What about the logs?")
        svc.add_assistant_message("inc-1", "I don't have access to logs yet.")

        history = svc.get_history("inc-1")
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"

    def test_initialize_with_assessment(self):
        svc = ConversationService()
        svc.initialize_with_assessment("inc-2", "incident details", "assessment text")

        history = svc.get_history("inc-2")
        assert len(history) == 2
        assert history[0]["content"] == "incident details"
        assert history[1]["content"] == "assessment text"

    def test_messages_after_initialization(self):
        svc = ConversationService()
        svc.initialize_with_assessment("inc-3", "details", "assessment")
        svc.add_user_message("inc-3", "followup question")

        history = svc.get_history("inc-3")
        assert len(history) == 3
        assert history[2]["role"] == "user"


class TestIncidentAnalysisService:
    @pytest.mark.asyncio
    async def test_analyze_incident_valid_response(self):
        """Test that a valid Claude response is parsed into IncidentAssessment."""
        mock_client = MagicMock(spec=ClaudeClient)
        mock_client.create_message = AsyncMock(return_value=VALID_ASSESSMENT_JSON)

        conversation_svc = ConversationService()
        service = IncidentAnalysisService(mock_client, conversation_svc)

        assessment = await service.analyze_incident(SAMPLE_INCIDENT)

        assert isinstance(assessment, IncidentAssessment)
        assert assessment.severity == "SEV-2"
        assert assessment.confidence == 0.65
        assert len(assessment.hypotheses) == 2
        mock_client.create_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_analyze_incident_invalid_json(self):
        """Test that invalid JSON from Claude raises ValueError."""
        mock_client = MagicMock(spec=ClaudeClient)
        mock_client.create_message = AsyncMock(return_value="not valid json at all")

        service = IncidentAnalysisService(mock_client, ConversationService())

        with pytest.raises(ValueError, match="invalid JSON"):
            await service.analyze_incident(SAMPLE_INCIDENT)

    @pytest.mark.asyncio
    async def test_analyze_incident_invalid_schema(self):
        """Test that valid JSON with wrong schema raises ValueError."""
        mock_client = MagicMock(spec=ClaudeClient)
        mock_client.create_message = AsyncMock(
            return_value=json.dumps({"summary": "test", "severity": "SEV-99"})
        )

        service = IncidentAnalysisService(mock_client, ConversationService())

        with pytest.raises(ValueError, match="did not match"):
            await service.analyze_incident(SAMPLE_INCIDENT)

    @pytest.mark.asyncio
    async def test_analyze_incident_markdown_fences_stripped(self):
        """Test that markdown code fences around JSON are handled."""
        mock_client = MagicMock(spec=ClaudeClient)
        fenced = f"```json\n{VALID_ASSESSMENT_JSON}\n```"
        mock_client.create_message = AsyncMock(return_value=fenced)

        service = IncidentAnalysisService(mock_client, ConversationService())
        assessment = await service.analyze_incident(SAMPLE_INCIDENT)

        assert assessment.severity == "SEV-2"

    @pytest.mark.asyncio
    async def test_send_message_updates_conversation(self):
        """Test that follow-up messages update conversation history."""
        mock_client = MagicMock(spec=ClaudeClient)
        mock_client.create_message = AsyncMock(
            return_value="Based on the timing, the deployment is likely related."
        )

        conversation_svc = ConversationService()
        conversation_svc.initialize_with_assessment("inc-1", "details", "assessment")

        service = IncidentAnalysisService(mock_client, conversation_svc)

        response = await service.send_message(
            "inc-1",
            "The deployment happened 4 minutes before the spike.",
            "Incident: Checkout latency spike",
        )

        assert "deployment" in response.lower()
        history = conversation_svc.get_history("inc-1")
        # Initial 2 + user message + assistant response = 4
        assert len(history) == 4
