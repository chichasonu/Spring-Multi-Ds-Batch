"""
Long-Term Memory
================
**Best choice:** A lightweight JSON-file store with optional SQLite backend.

Long-term memory persists **across sessions**. It is ideal for:
  - User preferences that should survive restarts.
  - Historical summaries of past conversations.
  - Learned facts the agent discovered over time.
  - Frequently-used project/task patterns.

Implementation
--------------
We use a simple JSON file (``~/.adk_agent/long_term_memory.json``) as the
default backend. For production workloads SQLite or a vector DB (e.g.
ChromaDB) would be swapped in via the same interface.

Why this is the best choice
---------------------------
- **Persistence:** survives process restarts and session resets.
- **Simplicity:** no external database required for development.
- **Structured search:** entries are indexed by namespace + tags.
- **Upgradeable:** the ``LongTermMemory`` interface is backend-agnostic;
  swap the file store for Postgres, Redis, or a vector DB without
  changing agent code.

Comparison with alternatives
----------------------------
+--------------------+-------------+-------------+------------------+
| Approach           | Persistence | Search      | Complexity       |
+--------------------+-------------+-------------+------------------+
| JSON file (chosen) | Yes         | Tag-based   | Very low         |
| SQLite             | Yes         | SQL queries | Low              |
| Redis              | Yes         | Key/pattern | Medium (infra)   |
| Vector DB          | Yes         | Semantic    | High (embeddings)|
+--------------------+-------------+-------------+------------------+

For this reference implementation we pick JSON file for zero-dependency
simplicity. The class exposes ``save/load/search`` so swapping backends
is a single-file change.
"""

from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any

DEFAULT_STORE_PATH = os.path.expanduser("~/.adk_agent/long_term_memory.json")


class LongTermMemory:
    """Thread-safe, file-backed long-term memory store."""

    def __init__(self, path: str = DEFAULT_STORE_PATH):
        self._path = Path(path)
        self._lock = threading.Lock()
        self._data: dict[str, list[dict[str, Any]]] = {}
        self._load()

    # ── Persistence ────────────────────────────────────────────────

    def _load(self) -> None:
        if self._path.exists():
            with open(self._path) as f:
                self._data = json.load(f)

    def _flush(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._path, "w") as f:
            json.dump(self._data, f, indent=2, default=str)

    # ── Core operations ────────────────────────────────────────────

    def store(self, namespace: str, content: str,
              tags: list[str] | None = None,
              metadata: dict[str, Any] | None = None) -> str:
        """Store a memory entry. Returns its generated ID."""
        with self._lock:
            entries = self._data.setdefault(namespace, [])
            entry_id = f"{namespace}_{len(entries)}_{int(time.time())}"
            entries.append({
                "id": entry_id,
                "content": content,
                "tags": tags or [],
                "metadata": metadata or {},
                "timestamp": time.time(),
            })
            self._flush()
            return entry_id

    def recall(self, namespace: str, limit: int = 10) -> list[dict[str, Any]]:
        """Retrieve the most recent entries in a namespace."""
        with self._lock:
            return list(reversed(self._data.get(namespace, [])[-limit:]))

    def search(self, query: str, namespace: str | None = None,
               tags: list[str] | None = None) -> list[dict[str, Any]]:
        """Search entries by substring match and optional tag filter."""
        results: list[dict[str, Any]] = []
        query_lower = query.lower()
        with self._lock:
            namespaces = [namespace] if namespace else list(self._data.keys())
            for ns in namespaces:
                for entry in self._data.get(ns, []):
                    if query_lower in entry["content"].lower():
                        if tags and not set(tags).intersection(entry.get("tags", [])):
                            continue
                        results.append({**entry, "namespace": ns})
        return sorted(results, key=lambda e: e["timestamp"], reverse=True)

    def store_conversation_summary(self, session_id: str,
                                   summary: str,
                                   key_facts: list[str] | None = None) -> str:
        """Convenience method to archive a conversation summary."""
        return self.store(
            namespace="conversation_history",
            content=summary,
            tags=["conversation", session_id],
            metadata={"session_id": session_id, "key_facts": key_facts or []},
        )

    def store_user_preference(self, key: str, value: Any) -> str:
        """Store a user preference that should persist across sessions."""
        return self.store(
            namespace="user_preferences",
            content=f"{key}={json.dumps(value)}",
            tags=["preference", key],
        )

    def get_user_preferences(self) -> dict[str, Any]:
        """Return the latest value for each preference key."""
        prefs: dict[str, Any] = {}
        for entry in self._data.get("user_preferences", []):
            parts = entry["content"].split("=", 1)
            if len(parts) == 2:
                prefs[parts[0]] = json.loads(parts[1])
        return prefs

    def clear(self, namespace: str | None = None) -> None:
        with self._lock:
            if namespace:
                self._data.pop(namespace, None)
            else:
                self._data.clear()
            self._flush()
