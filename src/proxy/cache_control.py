"""Inject cache_control breakpoints into Anthropic API request messages."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

logger = logging.getLogger(__name__)


class CacheBreakpoint(StrEnum):
    """Position in the messages list to inject a cache_control breakpoint."""

    SYSTEM = "system"
    LAST_USER = "last_user"
    ALL_TURNS = "all_turns"


@dataclass
class CacheControlInjector:
    """Inject ``cache_control: {type: ephemeral}`` at strategic breakpoints.

    Example::

        injector = CacheControlInjector(breakpoint=CacheBreakpoint.LAST_USER)
        patched = injector.inject(request_payload)
    """

    breakpoint: CacheBreakpoint = CacheBreakpoint.LAST_USER

    def inject(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Return a copy of *payload* with cache_control injected.

        Args:
            payload: Anthropic Messages API request dict.

        Returns:
            New dict with cache_control added at the configured breakpoint.

        """
        import copy  # noqa: PLC0415

        patched = copy.deepcopy(payload)
        if self.breakpoint == CacheBreakpoint.SYSTEM:
            self._inject_system(patched)
        elif self.breakpoint == CacheBreakpoint.LAST_USER:
            self._inject_last_user(patched)
        elif self.breakpoint == CacheBreakpoint.ALL_TURNS:
            self._inject_system(patched)
            self._inject_all_turns(patched)
        return patched

    @staticmethod
    def _cache_block() -> dict[str, str]:
        return {"type": "ephemeral"}

    def _inject_system(self, payload: dict[str, Any]) -> None:
        sys = payload.get("system")
        if isinstance(sys, str) and sys:
            payload["system"] = [{"type": "text", "text": sys, "cache_control": self._cache_block()}]
        elif isinstance(sys, list) and sys:
            sys[-1]["cache_control"] = self._cache_block()

    def _inject_last_user(self, payload: dict[str, Any]) -> None:
        messages: list[dict[str, Any]] = payload.get("messages", [])
        for msg in reversed(messages):
            if msg.get("role") == "user":
                content = msg.get("content")
                if isinstance(content, str):
                    msg["content"] = [{"type": "text", "text": content, "cache_control": self._cache_block()}]
                elif isinstance(content, list) and content:
                    content[-1]["cache_control"] = self._cache_block()
                break

    def _inject_all_turns(self, payload: dict[str, Any]) -> None:
        for msg in payload.get("messages", []):
            content = msg.get("content")
            if isinstance(content, list) and content:
                content[-1]["cache_control"] = self._cache_block()
