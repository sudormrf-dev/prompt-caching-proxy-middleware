"""Tests for CachingMiddleware."""

from __future__ import annotations

from src.proxy.cache_control import CacheBreakpoint, CacheControlInjector
from src.proxy.cache_store import CacheStore
from src.proxy.middleware import CachingMiddleware


def _make(ttl: int = 60) -> tuple[CachingMiddleware, list]:
    calls: list = []

    def client(payload: dict) -> dict:
        calls.append(payload)
        return {"id": "resp-1", "content": "ok"}

    m = CachingMiddleware(client, CacheControlInjector(CacheBreakpoint.LAST_USER), CacheStore(ttl=ttl))
    return m, calls


def test_first_call_hits_client() -> None:
    m, calls = _make()
    m.call({"model": "x", "messages": [{"role": "user", "content": "hi"}]})
    assert len(calls) == 1


def test_second_call_is_cached() -> None:
    m, calls = _make()
    payload = {"model": "x", "messages": [{"role": "user", "content": "hi"}]}
    m.call(payload)
    m.call(payload)
    assert len(calls) == 1


def test_different_payloads_call_client_twice() -> None:
    m, calls = _make()
    m.call({"model": "x", "messages": [{"role": "user", "content": "hi"}]})
    m.call({"model": "x", "messages": [{"role": "user", "content": "bye"}]})
    assert len(calls) == 2


def test_stats_after_hit() -> None:
    m, _ = _make()
    p = {"model": "x", "messages": [{"role": "user", "content": "hi"}]}
    m.call(p)
    m.call(p)
    s = m.stats()
    assert s["hits"] == 1
    assert s["misses"] == 1
    assert s["hit_rate"] == 0.5
