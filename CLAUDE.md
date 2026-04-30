# prompt-caching-proxy-middleware

## Purpose
Inject cache_control into Anthropic API payloads and memoize responses.

## Key Rules
- `CacheControlInjector.inject()` always deep-copies — never mutates input
- `CacheStore` is in-memory only — no Redis, no disk
- `CachingMiddleware` is the single entry point

## Test
```bash
python -m pytest tests/ -v --cov=src --cov-report=term-missing
```
