"""API endpoint tests using FastAPI's test client.

These tests mock the Claude API to verify HTTP behavior,
request validation, and error handling.
"""

from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from app.api.routes import set_analysis_service
from app.main import app
from app.schemas.incident import Hypothesis, IncidentAssessment
from app.services.conversation import ConversationService
from app.services.incident_analysis import IncidentAnalysisService

SAMPLE_ASSESSMENT = IncidentAssessment(
    summary="Checkout latency spike following deployment",
    severity="SEV-2",
    affected_service="payments-api",
    observations=["Latency increased 400%"],
    hypotheses=[
        Hypothesis(
            description="Deployment regression",
            evidence_for=["Temporal correlation"],
            evidence_against=[],
            confidence=0.7,
        )
    ],
    missing_information=["Application logs"],
    recommended_next_steps=["Review deployment diff"],
    confidence=0.65,
)


@pytest.fixture
def client():
    mock_service = MagicMock(spec=IncidentAnalysisService)
    mock_service.analyze_incident = AsyncMock(return_value=SAMPLE_ASSESSMENT)
    mock_service.send_message = AsyncMock(return_value="I'll investigate further.")
    mock_service._conversations = ConversationService()

    set_analysis_service(mock_service)

    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


class TestHealthEndpoint:
    def test_health(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "model" in data


class TestCreateIncident:
    def test_create_incident_success(self, client):
        response = client.post(
            "/api/incidents",
            json={
                "title": "Checkout latency spike",
                "affected_service": "payments-api",
                "description": "Checkout API latency increased approximately 400%",
                "symptoms": ["checkout requests timing out", "error rate increased"],
                "environment": "production",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Checkout latency spike"
        assert data["assessment"] is not None
        assert data["assessment"]["severity"] == "SEV-2"
        assert data["status"] == "investigating"

    def test_create_incident_invalid_input(self, client):
        response = client.post(
            "/api/incidents",
            json={
                "title": "",
                "affected_service": "api",
                "description": "Short",
                "symptoms": [],
                "environment": "prod",
            },
        )
        assert response.status_code == 422

    def test_create_incident_missing_fields(self, client):
        response = client.post("/api/incidents", json={"title": "incomplete"})
        assert response.status_code == 422


class TestGetIncident:
    def test_get_nonexistent_incident(self, client):
        response = client.get("/api/incidents/nonexistent")
        assert response.status_code == 404

    def test_get_incident_after_creation(self, client):
        create_resp = client.post(
            "/api/incidents",
            json={
                "title": "Test incident",
                "affected_service": "test-service",
                "description": "This is a test incident for API verification",
                "symptoms": ["test symptom"],
                "environment": "staging",
            },
        )
        incident_id = create_resp.json()["id"]

        get_resp = client.get(f"/api/incidents/{incident_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["id"] == incident_id


class TestSendMessage:
    def test_send_message_to_nonexistent_incident(self, client):
        response = client.post(
            "/api/incidents/nonexistent/messages",
            json={"message": "Hello"},
        )
        assert response.status_code == 404

    def test_send_message_success(self, client):
        create_resp = client.post(
            "/api/incidents",
            json={
                "title": "Test incident",
                "affected_service": "test-service",
                "description": "This is a test incident for messaging",
                "symptoms": ["test symptom"],
                "environment": "production",
            },
        )
        incident_id = create_resp.json()["id"]

        msg_resp = client.post(
            f"/api/incidents/{incident_id}/messages",
            json={"message": "The deployment happened 4 minutes ago."},
        )
        assert msg_resp.status_code == 200
        assert msg_resp.json()["role"] == "assistant"
        assert len(msg_resp.json()["content"]) > 0

    def test_send_empty_message_rejected(self, client):
        create_resp = client.post(
            "/api/incidents",
            json={
                "title": "Test",
                "affected_service": "svc",
                "description": "Test incident for empty message check",
                "symptoms": ["symptom"],
                "environment": "prod",
            },
        )
        incident_id = create_resp.json()["id"]

        msg_resp = client.post(
            f"/api/incidents/{incident_id}/messages",
            json={"message": ""},
        )
        assert msg_resp.status_code == 422
