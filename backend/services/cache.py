"""
SurakshaNet — Cache Service (Phase 16)
SHA-256 exact-match for text/URL, perceptual hash for media.
Redis in production; in-memory fallback for development.
Ref: Phase 16 Steps 16.1–16.8
"""

import json
import logging
from typing import Any, Dict, Optional

from backend.config import settings

logger = logging.getLogger(__name__)

# In-memory cache fallback for development
_memory_cache: Dict[str, str] = {}


class CacheService:
    """Redis-backed cache with in-memory fallback."""

    def __init__(self):
        self.redis_client = None
        self.ttl_seconds = 86400  # 24 hours
        self._initialize()

    def _initialize(self):
        """Try to connect to Redis; fall back to in-memory."""
        try:
            import redis
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD or None,
                decode_responses=True,
                socket_connect_timeout=2,
            )
            self.redis_client.ping()
            logger.info("Redis cache connected")
        except Exception:
            logger.info("Redis unavailable, using in-memory cache")
            self.redis_client = None

    async def get(self, content_hash: str) -> Optional[Dict[str, Any]]:
        """Get cached analysis result by content hash."""
        try:
            if self.redis_client:
                cached = self.redis_client.get(f"result:{content_hash}")
            else:
                cached = _memory_cache.get(f"result:{content_hash}")

            if cached:
                logger.info("Cache HIT", extra={"content_hash": content_hash[:16]})
                return json.loads(cached)

            logger.info("Cache MISS", extra={"content_hash": content_hash[:16]})
            return None

        except Exception as e:
            logger.warning(f"Cache get failed: {type(e).__name__}")
            return None

    async def set(self, content_hash: str, result: Dict[str, Any]):
        """Store analysis result in cache."""
        try:
            serialized = json.dumps(result, default=str)

            if self.redis_client:
                self.redis_client.setex(
                    f"result:{content_hash}",
                    self.ttl_seconds,
                    serialized
                )
            else:
                _memory_cache[f"result:{content_hash}"] = serialized

            logger.info("Cache SET", extra={"content_hash": content_hash[:16]})

        except Exception as e:
            logger.warning(f"Cache set failed: {type(e).__name__}")


# Singleton
cache_service = CacheService()
