# prompt-caching-proxy-middleware

Inject Anthropic `cache_control` breakpoints and memoize responses via a lightweight TTL store.

## Quick Start

```python
from src.proxy.cache_control import CacheControlInjector, CacheBreakpoint
from src.proxy.cache_store import CacheStore
from src.proxy.middleware import CachingMiddleware

middleware = CachingMiddleware(anthropic_client.messages.create, CacheControlInjector(), CacheStore(ttl=300))
response = middleware.call({"model": "claude-3-5-sonnet-20241022", "messages": [...]})
```

## License

MIT
