"""
Short-Term Memory
=================
**Best choice:** Google ADK's built-in ``session.state`` dictionary.

Short-term memory lives for the duration of a single session (conversation).
It is ideal for:
  - Tracking what the user has done in *this* conversation.
  - Carrying intermediate results between tool calls.
  - Maintaining conversation-level preferences.

Implementation
--------------
We wrap the ADK session state with a thin helper that organises entries by
namespace (e.g. ``tasks``, ``knowledge``, ``preferences``) and keeps an
automatic rolling window to prevent unbounded growth.

Why this is the best choice
---------------------------
- **Zero serialisation cost:** state lives in Python dicts, same process.
- **Automatic lifetime:** garbage-collected when the session ends.
- **ToolContext integration:** every tool function can read/write via
  ``tool_context.state`` without extra wiring.
"""

from __future__ import annotations
from collections import OrderedDict
from typing import Any


class ShortTermMemory:
    """Namespace-aware wrapper around a plain dict (the session state)."""

    def __init__(self, state: dict[str, Any], max_entries_per_ns: int = 100):
        self._state = state
        self._max = max_entries_per_ns

    # ── Core operations ────────────────────────────────────────────

    def put(self, namespace: str, key: str, value: Any) -> None:
        """Store a value under *namespace:key*, evicting the oldest if full."""
        ns = self._state.setdefault(f"stm:{namespace}", OrderedDict())
        ns[key] = value
        while len(ns) > self._max:
            ns.popitem(last=False)

    def get(self, namespace: str, key: str, default: Any = None) -> Any:
        ns = self._state.get(f"stm:{namespace}", {})
        return ns.get(key, default)

    def list_keys(self, namespace: str) -> list[str]:
        return list(self._state.get(f"stm:{namespace}", {}).keys())

    def clear(self, namespace: str | None = None) -> None:
        if namespace:
            self._state.pop(f"stm:{namespace}", None)
        else:
            to_delete = [k for k in self._state if k.startswith("stm:")]
            for k in to_delete:
                del self._state[k]

    # ── Convenience ────────────────────────────────────────────────

    def append_to_list(self, namespace: str, key: str, item: Any,
                       max_items: int = 50) -> None:
        lst = self.get(namespace, key, [])
        lst.append(item)
        if len(lst) > max_items:
            lst = lst[-max_items:]
        self.put(namespace, key, lst)

    def get_conversation_summary(self) -> dict[str, Any]:
        """Return a snapshot of all short-term memory namespaces."""
        return {
            k.removeprefix("stm:"): v
            for k, v in self._state.items()
            if k.startswith("stm:")
        }
