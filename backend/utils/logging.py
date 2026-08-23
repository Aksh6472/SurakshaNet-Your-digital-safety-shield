"""
SurakshaNet — Structured Logging
Attaches request ID, session token, content type, and processing stage to every log line.
NEVER logs raw message content, image data, audio data, or video data.
Ref: Phase 5 Step 5.8
"""

import logging
import json
import sys
from datetime import datetime, timezone
from typing import Optional


class StructuredFormatter(logging.Formatter):
    """
    JSON formatter for structured logging compatible with Cloud Logging.
    Produces one JSON object per log line for easy filtering and tracing.
    """

    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severity": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }

        # Add structured context fields if present
        for field in ("request_id", "session_id", "content_type", "stage", "latency_ms"):
            if hasattr(record, field):
                log_entry[field] = getattr(record, field)

        return json.dumps(log_entry)


def setup_logging(level: str = "INFO"):
    """Configure structured logging for the application."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredFormatter())

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    root_logger.handlers = [handler]


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a specific module."""
    return logging.getLogger(name)


def log_event(
    logger: logging.Logger,
    message: str,
    level: str = "info",
    request_id: Optional[str] = None,
    session_id: Optional[str] = None,
    content_type: Optional[str] = None,
    stage: Optional[str] = None,
    latency_ms: Optional[float] = None,
    **extra
):
    """
    Log a structured event with consistent fields.
    
    PRIVACY RULE: This function must NEVER be called with raw content
    (message text, image data, audio data, video data) as any parameter.
    Only metadata (lengths, types, statuses) should be logged.
    """
    log_func = getattr(logger, level.lower(), logger.info)

    # Create a record with extra fields
    extra_fields = {}
    if request_id:
        extra_fields["request_id"] = request_id
    if session_id:
        extra_fields["session_id"] = session_id[:8] + "..." if session_id else None
    if content_type:
        extra_fields["content_type"] = content_type
    if stage:
        extra_fields["stage"] = stage
    if latency_ms is not None:
        extra_fields["latency_ms"] = round(latency_ms, 2)

    log_func(message, extra=extra_fields)
