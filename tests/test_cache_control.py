"""Tests for CacheControlInjector."""

from __future__ import annotations

from src.proxy.cache_control import CacheBreakpoint, CacheControlInjector


def _payload(system: str = "You are helpful.", msgs: list | None = None) -> dict:
    return {
        "model": "claude-3-5-sonnet-20241022",
        "system": system,
        "messages": msgs or [{"role": "user", "content": "Hello"}],
    }


def test_inject_system_string() -> None:
    inj = CacheControlInjector(CacheBreakpoint.SYSTEM)
    result = inj.inject(_payload())
    sys = result["system"]
    assert isinstance(sys, list)
    assert sys[0]["cache_control"] == {"type": "ephemeral"}


def test_inject_last_user_string() -> None:
    inj = CacheControlInjector(CacheBreakpoint.LAST_USER)
    result = inj.inject(_payload())
    msg = result["messages"][0]
    assert isinstance(msg["content"], list)
    assert msg["content"][0]["cache_control"] == {"type": "ephemeral"}


def test_inject_last_user_only_last() -> None:
    msgs = [
        {"role": "user", "content": "first"},
        {"role": "assistant", "content": "reply"},
        {"role": "user", "content": "second"},
    ]
    inj = CacheControlInjector(CacheBreakpoint.LAST_USER)
    result = inj.inject(_payload(msgs=msgs))
    last = result["messages"][2]
    assert isinstance(last["content"], list)
    first = result["messages"][0]
    assert isinstance(first["content"], str)


def test_inject_all_turns() -> None:
    msgs = [
        {"role": "user", "content": [{"type": "text", "text": "hi"}]},
        {"role": "assistant", "content": [{"type": "text", "text": "hello"}]},
    ]
    inj = CacheControlInjector(CacheBreakpoint.ALL_TURNS)
    result = inj.inject(_payload(msgs=msgs))
    for msg in result["messages"]:
        assert msg["content"][-1].get("cache_control") == {"type": "ephemeral"}


def test_original_not_mutated() -> None:
    payload = _payload()
    inj = CacheControlInjector(CacheBreakpoint.LAST_USER)
    inj.inject(payload)
    assert isinstance(payload["messages"][0]["content"], str)


def test_inject_no_messages() -> None:
    inj = CacheControlInjector(CacheBreakpoint.LAST_USER)
    result = inj.inject({"model": "x", "messages": []})
    assert result["messages"] == []
