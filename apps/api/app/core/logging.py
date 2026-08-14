"""Structured logging configuration.

Logs incident IDs, model info, and request lifecycle events.
Never logs API keys or sensitive environment variables.
"""

import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    root = logging.getLogger("incident_commander")
    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    if not root.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        root.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(f"incident_commander.{name}")
