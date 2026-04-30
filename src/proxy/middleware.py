"""CachingMiddleware: wraps a callable API client with cache_control injection + response caching."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

    from src.proxy.cache_control import CacheControlInjector
    from src.proxy.cache_store import CacheStore

logger = logging.getLogger(__name__)


class CachingMiddleware:
    """Wrap an API-calling function with prompt-cache injection and response memoisation.

    Example::

        middleware = CachingMiddleware(client_fn, injector, store)
        response = middleware.call(payload)
    """

    def __init__(
        self,
        client: Callable[[dict[str, Any]], dict[str, Any]],
        injector: CacheControlInjector,
        store: CacheStore,
    ) -> None:
        """Initialise the middleware.

        Args:
            client: Callable that accepts a request dict and returns a response dict.
            injector: Cache-control injector to apply before calling *client*.
            store: Response cache store.

        """
        self._client = client
        self._injector = injector
        self._store = store

    def call(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Inject cache_control, check cache, then call client if miss.

        Args:
            payload: Raw API request dict.

        Returns:
            API response dict (from cache or live call).

        """
        patched = self._injector.inject(payload)
        key = self._store.fingerprint(patched)
        cached = self._store.get(key)
        if cached is not None:
            logger.debug("Cache HIT for key %s…", key[:8])
            return cached
        logger.debug("Cache MISS for key %s…", key[:8])
        response = self._client(patched)
        self._store.put(key, response)
        return response

    def stats(self) -> dict[str, float | int]:
        """Return cache hit/miss statistics.

        Returns:
            Dict with ``hits``, ``misses``, ``hit_rate``, ``size``.

        """
        return {
            "hits": self._store.hits,
            "misses": self._store.misses,
            "hit_rate": self._store.hit_rate(),
            "size": self._store.size(),
        }
