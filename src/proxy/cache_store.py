"""In-memory TTL cache store for prompt-cache hit tracking."""

from __future__ import annotations

import hashlib
import json
import logging
import time
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

_DEFAULT_TTL = 300.0


@dataclass
class CacheEntry:
    """A single cache entry with expiry."""

    payload: dict[str, Any]
    created_at: float
    ttl: float

    def is_expired(self, now: float | None = None) -> bool:
        """Return True if this entry has expired."""
        t = now if now is not None else time.time()
        return (t - self.created_at) > self.ttl


class CacheStore:
    """TTL-bounded in-memory store keyed by request fingerprint.

    Example::

        store = CacheStore(ttl=300)
        key = store.fingerprint(payload)
        store.put(key, response)
        hit = store.get(key)
    """

    def __init__(self, ttl: float = _DEFAULT_TTL) -> None:
        """Initialise the cache store.

        Args:
            ttl: Time-to-live in seconds for each entry.

        """
        self._ttl = ttl
        self._store: dict[str, CacheEntry] = {}
        self.hits = 0
        self.misses = 0

    @staticmethod
    def fingerprint(payload: dict[str, Any]) -> str:
        """Return a stable SHA-256 fingerprint for *payload*.

        Args:
            payload: Request dict to hash.

        Returns:
            Hex digest string.

        """
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw.encode()).hexdigest()

    def put(self, key: str, response: dict[str, Any]) -> None:
        """Store *response* under *key*.

        Args:
            key: Cache key (typically a fingerprint).
            response: Response dict to cache.

        """
        self._store[key] = CacheEntry(payload=response, created_at=time.time(), ttl=self._ttl)

    def get(self, key: str) -> dict[str, Any] | None:
        """Retrieve cached response for *key*, or None on miss/expiry.

        Args:
            key: Cache key.

        Returns:
            Cached response dict, or None.

        """
        entry = self._store.get(key)
        if entry is None or entry.is_expired():
            self._store.pop(key, None)
            self.misses += 1
            return None
        self.hits += 1
        return entry.payload

    def hit_rate(self) -> float:
        """Return cache hit rate as a fraction 0.0-1.0."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0

    def size(self) -> int:
        """Return number of live (non-expired) entries."""
        now = time.time()
        return sum(1 for e in self._store.values() if not e.is_expired(now))
