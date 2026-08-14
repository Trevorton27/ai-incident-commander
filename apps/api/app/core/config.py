"""Application configuration loaded from environment variables.

All model and API settings are centralized here so nothing is hard-coded
in route handlers or services.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"

    api_port: int = 8000
    api_host: str = "0.0.0.0"

    # Frontend origin for CORS
    frontend_url: str = "http://localhost:3000"

    log_level: str = "INFO"

    model_config = {"env_file": "../../.env", "env_file_encoding": "utf-8", "extra": "ignore"}


def get_settings() -> Settings:
    return Settings()
