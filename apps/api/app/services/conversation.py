"""In-memory conversation storage for Module 1.

Conversation history is stored per-incident in a dictionary.
This service is designed so persistent storage (database) can
replace the in-memory dict in a later module without changing
the interface used by route handlers.
"""

from __future__ import annotations

from app.core.logging import get_logger
from app.schemas.incident import ConversationMessage

logger = get_logger("conversation")


class ConversationService:
    """Manages conversation history for incidents."""

    def __init__(self) -> None:
        # incident_id -> list of messages in Anthropic API format
        self._histories: dict[str, list[dict[str, str]]] = {}
        # incident_id -> list of typed conversation messages for API responses
        self._messages: dict[str, list[ConversationMessage]] = {}

    def get_history(self, incident_id: str) -> list[dict[str, str]]:
        """Get conversation history in Anthropic messages format.

        Returns the list of {"role": ..., "content": ...} dicts
        that can be passed directly to the Messages API for
        multi-turn conversation context.
        """
        return self._histories.get(incident_id, [])

    def get_messages(self, incident_id: str) -> list[ConversationMessage]:
        """Get typed conversation messages for API responses."""
        return self._messages.get(incident_id, [])

    def add_user_message(self, incident_id: str, content: str) -> None:
        """Record a user message in the conversation."""
        self._ensure_exists(incident_id)
        self._histories[incident_id].append({"role": "user", "content": content})
        self._messages[incident_id].append(ConversationMessage(role="user", content=content))
        logger.info("User message added: incident=%s, length=%d", incident_id, len(content))

    def add_assistant_message(self, incident_id: str, content: str) -> None:
        """Record an assistant message in the conversation."""
        self._ensure_exists(incident_id)
        self._histories[incident_id].append({"role": "assistant", "content": content})
        self._messages[incident_id].append(ConversationMessage(role="assistant", content=content))
        logger.info("Assistant message added: incident=%s", incident_id)

    def initialize_with_assessment(
        self, incident_id: str, incident_description: str, assessment_text: str
    ) -> None:
        """Set up initial conversation context from the incident submission and assessment.

        The first user message contains the incident details, and the first
        assistant message contains the initial assessment. This provides
        Claude with full context for follow-up questions.
        """
        self._histories[incident_id] = [
            {"role": "user", "content": incident_description},
            {"role": "assistant", "content": assessment_text},
        ]
        self._messages[incident_id] = []
        logger.info("Conversation initialized: incident=%s", incident_id)

    def _ensure_exists(self, incident_id: str) -> None:
        if incident_id not in self._histories:
            self._histories[incident_id] = []
            self._messages[incident_id] = []
