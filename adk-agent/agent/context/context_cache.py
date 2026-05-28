"""
Context Caching
===============
Caches expensive context (large documents, API results, computed summaries)
so that repeated agent turns do not re-fetch the same data.

How it works
------------
1. **TTL-based eviction:** each entry has a configurable time-to-live.
2. **Size-bounded:** a maximum number of entries prevents memory bloat.
3. **Integration with ToolContext:** tool functions can call
   ``cache.get_or_fetch(key, fetcher)`` inside any tool to transparently
   cache results.
4. **Session-scoped:** the cache is stored inside session state under
   the ``ctx_cache`` key, so it is automatically scoped to the session.

Usage inside a tool function
----------------------------
    from agent.context import ContextCache

    def my_tool(query: str, tool_context: ToolContext) -> str:
        cache = ContextCache(tool_context.state)

        def fetch():
            return expensive_api_call(query)

        return cache.get_or_fetch(f"result:{query}", fetch, ttl=300)
"""

from __future__ import annotations

import time
from typing import Any, Callable


class ContextCache:
    """Session-state-backed context cache with TTL eviction."""

    def __init__(self, state: dict[str, Any], max_entries: int = 200):
        self._state = state
        self._max = max_entries
        # Initialise the cache namespace in state if absent
        if "ctx_cache" not in self._state:
            self._state["ctx_cache"] = {}

    @property
    def _cache(self) -> dict[str, dict[str, Any]]:
        return self._state["ctx_cache"]

    def get(self, key: str) -> Any | None:
        """Return cached value if it exists and has not expired."""
        entry = self._cache.get(key)
        if entry is None:
            return None
        if entry["expires_at"] and time.time() > entry["expires_at"]:
            del self._cache[key]
            return None
        entry["last_accessed"] = time.time()
        entry["hits"] += 1
        return entry["value"]

    def put(self, key: str, value: Any, ttl: float = 600) -> None:
        """Store a value with a TTL (seconds). 0 = no expiry."""
        self._evict_if_full()
        self._cache[key] = {
            "value": value,
            "created_at": time.time(),
            "expires_at": time.time() + ttl if ttl > 0 else None,
            "last_accessed": time.time(),
            "hits": 0,
        }

    def get_or_fetch(self, key: str, fetcher: Callable[[], Any],
                     ttl: float = 600) -> Any:
        """Return cached value, or call *fetcher* and cache the result."""
        cached = self.get(key)
        if cached is not None:
            return cached
        value = fetcher()
        self.put(key, value, ttl=ttl)
        return value

    def invalidate(self, key: str) -> None:
        self._cache.pop(key, None)

    def clear(self) -> None:
        self._cache.clear()

    def stats(self) -> dict[str, Any]:
        """Return cache hit/miss statistics."""
        total_hits = sum(e["hits"] for e in self._cache.values())
        return {
            "entries": len(self._cache),
            "total_hits": total_hits,
            "keys": list(self._cache.keys()),
        }

    def _evict_if_full(self) -> None:
        """Remove expired entries first, then LRU if still full."""
        now = time.time()
        expired = [k for k, v in self._cache.items()
                   if v["expires_at"] and now > v["expires_at"]]
        for k in expired:
            del self._cache[k]

        while len(self._cache) >= self._max:
            oldest_key = min(self._cache, key=lambda k: self._cache[k]["last_accessed"])
            del self._cache[oldest_key]
