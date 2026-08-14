"""Optional integration tests that call the real Anthropic API.

These tests are skipped unless ANTHROPIC_API_KEY is set in the environment.
They verify the full pipeline from incident submission through Claude
analysis to structured output validation.

Run with: ANTHROPIC_API_KEY=sk-... pytest tests/test_integration.py -v
"""

import os

import pytest

from app.core.config import Settings
from app.schemas.incident import IncidentCreate
from app.services.claude_client import ClaudeClient
from app.services.conversation import ConversationService
from app.services.incident_analysis import IncidentAnalysisService

SKIP_REASON = "ANTHROPIC_API_KEY not set — skipping integration tests"
has_api_key = bool(os.environ.get("ANTHROPIC_API_KEY"))


@pytest.mark.skipif(not has_api_key, reason=SKIP_REASON)
class TestIntegration:
    @pytest.fixture
    def service(self):
        settings = Settings()
        client = ClaudeClient(settings)
        conversation = ConversationService()
        return IncidentAnalysisService(client, conversation)

    @pytest.mark.asyncio
    async def test_full_incident_analysis(self, service):
        """End-to-end: submit incident -> Claude analysis -> validated assessment."""
        incident = IncidentCreate(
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

        assessment = await service.analyze_incident(incident)

        assert assessment.severity in ("SEV-1", "SEV-2", "SEV-3", "SEV-4")
        assert 0.0 <= assessment.confidence <= 1.0
        assert len(assessment.observations) > 0
        assert len(assessment.hypotheses) > 0
        assert len(assessment.recommended_next_steps) > 0

        for h in assessment.hypotheses:
            assert 0.0 <= h.confidence <= 1.0
