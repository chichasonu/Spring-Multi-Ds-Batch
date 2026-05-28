# Tool Context Guide — Google ADK

## What is ToolContext?

`ToolContext` is a runtime object that Google ADK automatically injects into
tool functions when they are called by an agent. It provides tools with access
to the agent's runtime environment — most importantly the **session state**
(which serves as short-term memory).

```python
from google.adk.tools import ToolContext

def my_tool(query: str, tool_context: ToolContext) -> str:
    # Read from session state
    previous = tool_context.state.get("last_query", "none")

    # Write to session state
    tool_context.state["last_query"] = query

    return f"Previous query was: {previous}"
```

## How to Use ToolContext

### 1. Declare it as a parameter

Add `tool_context: ToolContext` as the **last parameter** of your tool function.
ADK detects it by name and type and injects it automatically — the LLM never
sees this parameter in the tool schema.

```python
def create_task(
    title: str,
    priority: str = "MEDIUM",
    tool_context: ToolContext | None = None,   # ← injected by ADK
) -> dict:
    ...
```

> **Tip:** Make it `Optional` with a default of `None` so the function can also
> be called directly in tests without ADK.

### 2. Access session state (short-term memory)

`tool_context.state` is a plain `dict[str, Any]` that persists for the
lifetime of the session. All agents and tools within the same session share
this dict.

```python
# Store data
tool_context.state["recent_tasks"] = [{"id": 1, "title": "Fix bug"}]

# Read data
cached = tool_context.state.get("task_stats")
```

### 3. Use state for cross-agent communication

Because all sub-agents share the same session state, one agent's tools can
write data that another agent's tools read:

```
task_manager tools  ──write──►  state["recent_tasks"]
                                        │
analyst tools       ──read───►  state["recent_tasks"]
```

This is the primary mechanism for **short-term memory** in this system.

### 4. Integrate with context caching

Combine `ToolContext` with the `ContextCache` helper to avoid redundant API
calls:

```python
from agent.context import ContextCache

def list_tasks(tool_context: ToolContext) -> list[dict]:
    cache = ContextCache(tool_context.state)

    def fetch():
        resp = httpx.get("http://localhost:8080/api/tasks")
        return resp.json()

    # Returns cached result if called again within 5 minutes
    return cache.get_or_fetch("all_tasks", fetch, ttl=300)
```

## ToolContext Properties

| Property | Type | Description |
|----------|------|-------------|
| `state` | `dict[str, Any]` | Session state — the shared short-term memory |
| `actions` | `Actions` | Control flow actions (skip summarisation, etc.) |
| `function_call_id` | `str` | Unique ID for this specific tool invocation |

## Session State Conventions

This project uses the following state keys by convention:

| Key | Set by | Description |
|-----|--------|-------------|
| `last_action` | All tools | Human-readable description of the last action taken |
| `recent_tasks` | Task tools | Rolling list of recently created/modified tasks |
| `recent_articles` | Knowledge tools | Rolling list of recently accessed articles |
| `last_search` | Search tools | Details of the last search (type, keyword, count) |
| `task_stats` | `get_task_stats` | Latest task statistics snapshot |
| `last_report` | `generate_project_report` | Most recent project report |
| `workload_comparison` | `compare_workloads` | Latest workload comparison data |
| `update_history` | `update_task` | Rolling log of task updates |
| `user_preferences` | Session manager | Preferences loaded from long-term memory |
| `past_conversations` | Session manager | Summaries of previous sessions |
| `ctx_cache` | ContextCache | TTL-based cache for expensive lookups |
| `stm:*` | ShortTermMemory | Namespaced short-term memory entries |

## Memory Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Session (In-Memory)                       │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Session State (dict)                                │   │
│  │  ├── Short-Term Memory (stm:* keys)                  │   │
│  │  │   └── Rolling window, auto-evicted                │   │
│  │  ├── Context Cache (ctx_cache key)                   │   │
│  │  │   └── TTL-based, LRU eviction                     │   │
│  │  └── Tool outputs (last_action, recent_tasks, ...)   │   │
│  └──────────────────────────────────────────────────────┘   │
│                         │                                    │
│                    on session close                           │
│                         ▼                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Long-Term Memory (JSON file / DB)                   │   │
│  │  ├── conversation_history (summaries)                │   │
│  │  ├── user_preferences (persisted prefs)              │   │
│  │  └── learned_facts (discovered knowledge)            │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Short-Term Memory (Best Choice: Session State)

- **What:** In-process Python dict living inside `session.state`
- **Lifetime:** Current session only
- **Best for:** Conversation context, intermediate results, tool outputs
- **Why chosen:** Zero serialisation cost, automatic cleanup, direct
  ToolContext integration

### Long-Term Memory (Best Choice: JSON File Store)

- **What:** File-backed (`~/.adk_agent/long_term_memory.json`) key-value store
- **Lifetime:** Persists across sessions
- **Best for:** User preferences, conversation summaries, learned facts
- **Why chosen:** Zero-dependency, no external infra, structured search,
  easy to swap for SQLite/Redis/Vector DB in production

## Example: Full Tool with ToolContext

```python
import httpx
from google.adk.tools import ToolContext
from agent.context import ContextCache

API_BASE = "http://localhost:8080"

def search_and_cache(
    keyword: str,
    tool_context: ToolContext | None = None,
) -> list[dict]:
    """Search tasks with caching and state tracking."""

    if tool_context:
        cache = ContextCache(tool_context.state)
        results = cache.get_or_fetch(
            f"search:{keyword}",
            lambda: httpx.get(
                f"{API_BASE}/api/tasks/search",
                params={"keyword": keyword},
            ).json(),
            ttl=120,
        )
        tool_context.state["last_search"] = {
            "keyword": keyword,
            "count": len(results),
        }
        return results
    else:
        resp = httpx.get(
            f"{API_BASE}/api/tasks/search",
            params={"keyword": keyword},
        )
        return resp.json()
```
