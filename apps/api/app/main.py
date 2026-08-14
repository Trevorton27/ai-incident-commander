"""FastAPI application entry point.

Initializes the application, validates configuration, sets up
CORS for the frontend, and wires together the service layer.
"""

import sys
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router, set_analysis_service
from app.core.config import get_settings
from app.core.logging import get_logger, setup_logging
from app.services.claude_client import ClaudeClient
from app.services.conversation import ConversationService
from app.services.incident_analysis import IncidentAnalysisService

settings = get_settings()
setup_logging(settings.log_level)
logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Validate configuration and initialize services on startup."""
    if not settings.anthropic_api_key:
        logger.error(
            "ANTHROPIC_API_KEY is not set. Create a .env file or set the environment variable."
        )
        sys.exit(1)

    logger.info("Starting AI Incident Commander API")
    logger.info("Model: %s", settings.anthropic_model)
    logger.info("Frontend URL: %s", settings.frontend_url)

    # Wire up the service layer:
    # route -> IncidentAnalysisService -> ClaudeClient -> Anthropic SDK
    claude_client = ClaudeClient(settings)
    conversation_service = ConversationService()
    analysis_service = IncidentAnalysisService(claude_client, conversation_service)

    set_analysis_service(analysis_service)
    logger.info("Services initialized")

    yield


app = FastAPI(
    title="AI Incident Commander",
    description="AI-assisted production incident investigation platform",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "healthy",
        "model": settings.anthropic_model,
        "version": "0.1.0",
    }


app.include_router(router)
