"""Tests for CacheStore."""

from __future__ import annotations

from src.proxy.cache_store import CacheStore


def test_put_and_get() -> None:
    s = CacheStore(ttl=60)
    s.put("k1", {"answer": 42})
    assert s.get("k1") == {"answer": 42}


def test_miss_returns_none() -> None:
    s = CacheStore()
    assert s.get("ghost") is None


def test_expiry(monkeypatch: object) -> None:
    import time as t  # noqa: PLC0415
    future = t.time() + 100
    s = CacheStore(ttl=1)
    s.put("k", {"v": 1})
    monkeypatch.setattr(t, "time", lambda: future)  # type: ignore[attr-defined]
    assert s.get("k") is None


def test_hit_rate() -> None:
    s = CacheStore(ttl=60)
    s.put("k", {"v": 1})
    s.get("k")
    s.get("k")
    s.get("miss")
    assert s.hit_rate() == 2 / 3


def test_fingerprint_stable() -> None:
    p = {"model": "x", "messages": [{"role": "user", "content": "hi"}]}
    assert CacheStore.fingerprint(p) == CacheStore.fingerprint(p)


def test_fingerprint_different() -> None:
    a = {"model": "x", "messages": [{"role": "user", "content": "hi"}]}
    b = {"model": "x", "messages": [{"role": "user", "content": "bye"}]}
    assert CacheStore.fingerprint(a) != CacheStore.fingerprint(b)


def test_size() -> None:
    s = CacheStore(ttl=60)
    assert s.size() == 0
    s.put("k1", {"v": 1})
    s.put("k2", {"v": 2})
    assert s.size() == 2


def test_hit_rate_zero_when_empty() -> None:
    assert CacheStore().hit_rate() == 0.0
