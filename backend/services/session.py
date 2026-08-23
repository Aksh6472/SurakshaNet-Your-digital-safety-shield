"""
SurakshaNet — Session Management
Manages anonymous session tokens for rate limiting and request tracking.
No PII stored: only anonymous tokens and timestamps.
Ref: Phase 5 Step 5.2
"""

import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Optional

logger = logging.getLogger(__name__)

# In-memory session store (for development; Firestore in production)
_sessions: Dict[str, Dict] = {}


def create_session() -> str:
    """Create a new anonymous session and return the session token."""
    session_id = str(uuid.uuid4())
    _sessions[session_id] = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_active": datetime.now(timezone.utc).isoformat(),
        "request_count": 0,
    }
    logger.info(f"Session created: {session_id[:8]}...")
    return session_id


def get_or_create_session(session_id: Optional[str] = None) -> str:
    """Get existing session or create a new one."""
    if session_id and session_id in _sessions:
        _sessions[session_id]["last_active"] = datetime.now(timezone.utc).isoformat()
        return session_id
    return create_session()


def increment_request_count(session_id: str) -> int:
    """Increment and return the request count for rate limiting."""
    if session_id in _sessions:
        _sessions[session_id]["request_count"] += 1
        return _sessions[session_id]["request_count"]
    return 0


def check_rate_limit(session_id: str, limit: int = 30) -> bool:
    """Check if session has exceeded rate limit. Returns True if within limit."""
    if session_id not in _sessions:
        return True
    return _sessions[session_id].get("request_count", 0) < limit
