"""Thin wrapper around the Anthropic SDK.

This client handles SDK initialization and provides methods that map
directly to Claude API capabilities used in Module 1:
- Basic message creation
- Streaming message creation
- Model configuration

The abstraction is intentionally thin — a developer reading this file
should clearly see how the Anthropic Python SDK works.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

import anthropic

from app.core.config import Settings
from app.core.logging import get_logger

logger = get_logger("claude_client")


class ClaudeClient:
    """Manages the Anthropic SDK client and API calls."""

    def __init__(self, settings: Settings) -> None:
        if not settings.anthropic_api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY is required. Set it in your .env file or environment variables."
            )

        # The Anthropic client is initialized once and reused.
        # The API key is passed explicitly rather than relying on env auto-detection
        # to make the dependency visible.
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self._async_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._model = settings.anthropic_model
        logger.info("Claude client initialized with model=%s", self._model)

    async def create_message(
        self,
        *,
        system: str,
        messages: list[dict[str, str]],
        max_tokens: int = 4096,
        temperature: float = 0.0,
    ) -> str:
        """Send a messages API request and return the text response.

        Temperature is set to 0.0 by default for incident analysis
        to maximize consistency and reduce hallucination.
        """
        logger.info(
            "Creating message: model=%s, messages=%d, max_tokens=%d, temperature=%.1f",
            self._model,
            len(messages),
            max_tokens,
            temperature,
        )

        response = await self._async_client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system,
            messages=messages,  # type: ignore[arg-type]
        )

        logger.info(
            "Response received: input_tokens=%d, output_tokens=%d, stop_reason=%s",
            response.usage.input_tokens,
            response.usage.output_tokens,
            response.stop_reason,
        )

        # Extract text from the first TextBlock in the response
        for block in response.content:
            if hasattr(block, "text"):
                return block.text
        return ""

    async def stream_message(
        self,
        *,
        system: str,
        messages: list[dict[str, str]],
        max_tokens: int = 4096,
        temperature: float = 0.0,
    ) -> AsyncGenerator[str, None]:
        """Stream a messages API response, yielding text deltas as they arrive.

        This uses the Anthropic SDK's streaming interface. Each yielded string
        is a text delta — a fragment of the response as Claude generates it.
        The frontend can display these incrementally for real-time feedback.
        """
        logger.info(
            "Starting stream: model=%s, messages=%d",
            self._model,
            len(messages),
        )

        async with self._async_client.messages.stream(
            model=self._model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system,
            messages=messages,  # type: ignore[arg-type]
        ) as stream:
            async for text in stream.text_stream:
                yield text

    @property
    def model(self) -> str:
        return self._model
