"""Tests for Pydantic schema validation.

Validates that incident input, assessment parsing, and edge cases
are handled correctly by the data models.
"""

import pytest
from pydantic import ValidationError

from app.schemas.incident import (
    Hypothesis,
    IncidentAssessment,
    IncidentCreate,
    MessageRequest,
)


class TestIncidentCreate:
    def test_valid_incident(self):
        incident = IncidentCreate(
            title="Checkout latency spike",
            affected_service="payments-api",
            description="Checkout API latency increased approximately 400%",
            symptoms=["checkout requests timing out", "error rate increased"],
            environment="production",
        )
        assert incident.title == "Checkout latency spike"
        assert len(incident.symptoms) == 2
        assert incident.reported_severity is None

    def test_with_optional_severity(self):
        incident = IncidentCreate(
            title="DB connection pool exhaustion",
            affected_service="user-service",
            description="Connection pool hitting max connections",
            symptoms=["slow queries"],
            environment="production",
            reported_severity="SEV-2",
        )
        assert incident.reported_severity == "SEV-2"

    def test_empty_title_rejected(self):
        with pytest.raises(ValidationError):
            IncidentCreate(
                title="",
                affected_service="api",
                description="Something broke badly in production",
                symptoms=["errors"],
                environment="prod",
            )

    def test_short_description_rejected(self):
        with pytest.raises(ValidationError):
            IncidentCreate(
                title="Test",
                affected_service="api",
                description="Short",
                symptoms=["errors"],
                environment="prod",
            )

    def test_empty_symptoms_rejected(self):
        with pytest.raises(ValidationError):
            IncidentCreate(
                title="Test incident",
                affected_service="api",
                description="Something is wrong with the service",
                symptoms=[],
                environment="prod",
            )


class TestIncidentAssessment:
    def test_valid_assessment(self):
        assessment = IncidentAssessment(
            summary="Checkout latency spike following deployment",
            severity="SEV-2",
            affected_service="payments-api",
            observations=["Latency increased 400%", "Timing correlates with deployment"],
            hypotheses=[
                Hypothesis(
                    description="Deployment introduced performance regression",
                    evidence_for=["Temporal correlation"],
                    evidence_against=["No direct code evidence yet"],
                    confidence=0.7,
                )
            ],
            missing_information=["Application logs", "Database metrics"],
            recommended_next_steps=["Check deployment diff", "Review application logs"],
            confidence=0.65,
        )
        assert assessment.severity == "SEV-2"
        assert assessment.confidence == 0.65
        assert len(assessment.hypotheses) == 1

    def test_invalid_severity_rejected(self):
        with pytest.raises(ValidationError):
            IncidentAssessment(
                summary="Test",
                severity="SEV-5",
                affected_service="api",
                observations=[],
                hypotheses=[],
                missing_information=[],
                recommended_next_steps=[],
                confidence=0.5,
            )

    def test_confidence_out_of_range(self):
        with pytest.raises(ValidationError):
            IncidentAssessment(
                summary="Test",
                severity="SEV-2",
                affected_service="api",
                observations=[],
                hypotheses=[],
                missing_information=[],
                recommended_next_steps=[],
                confidence=1.5,
            )

    def test_hypothesis_confidence_out_of_range(self):
        with pytest.raises(ValidationError):
            Hypothesis(
                description="Test",
                evidence_for=[],
                evidence_against=[],
                confidence=-0.1,
            )

    def test_assessment_from_json(self):
        """Simulate parsing Claude's JSON response through Pydantic."""
        raw_json = {
            "summary": "Service degradation detected",
            "severity": "SEV-3",
            "affected_service": "search-api",
            "observations": ["Elevated error rates"],
            "hypotheses": [
                {
                    "description": "Upstream dependency failure",
                    "evidence_for": ["Error logs mention timeout"],
                    "evidence_against": [],
                    "confidence": 0.6,
                }
            ],
            "missing_information": ["Dependency health checks"],
            "recommended_next_steps": ["Check upstream service status"],
            "confidence": 0.55,
        }
        assessment = IncidentAssessment.model_validate(raw_json)
        assert assessment.severity == "SEV-3"
        assert assessment.hypotheses[0].confidence == 0.6


class TestMessageRequest:
    def test_valid_message(self):
        msg = MessageRequest(message="The deployment happened 4 minutes before the spike.")
        assert len(msg.message) > 0

    def test_empty_message_rejected(self):
        with pytest.raises(ValidationError):
            MessageRequest(message="")
