# AI Agent System — Spring API + MCP Tools + Google ADK

A production-ready reference implementation of a **multi-agent AI system** that combines:

1. **Java Spring Boot REST API** — Task, knowledge & transaction management backend (H2 in-memory DB)
2. **MCP Tool Server** — Exposes the API as Model Context Protocol tools (28 tools)
3. **Google ADK Multi-Agent System** — Orchestrator + 4 sub-agents with multi-turn conversation support, memory, caching, and tool context

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        User / Client                          │
└────────────────────────────┬─────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────┐
│               Root Orchestrator Agent (Supervisor)            │
│          ┌──────────┬────────────┬──────────────┐            │
│          ▼          ▼            ▼              ▼            │
│   ┌────────────┐ ┌────────┐ ┌───────────┐ ┌───────────┐    │
│   │Transaction │ │  Task  │ │ Knowledge │ │  Analyst  │    │
│   │  Manager   │ │Manager │ │  Expert   │ │           │    │
│   └─────┬──────┘ └───┬────┘ └─────┬─────┘ └─────┬─────┘    │
│         │            │            │              │          │
│         └────────────┴────────────┴──────────────┘          │
│                             │                                │
│              Tool Context + Session State                     │
│              (Short-Term Memory + Context Cache)              │
└─────────────────────────────┬────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │   MCP Tool Server  │
                    └─────────┬─────────┘
                              │ HTTP
                    ┌─────────┴─────────┐
                    │  Spring Boot API   │
                    │  (H2 In-Memory)    │
                    └───────────────────┘
```

## Components

### 1. Spring Boot REST API (`spring-api/`)

Full CRUD API for tasks, projects, knowledge articles, and financial transactions.

| Resource | Endpoints |
|----------|-----------|
| Tasks | `POST/GET/PUT/DELETE /api/tasks`, `/api/tasks/search`, `/api/tasks/status/{s}`, `/api/tasks/stats` |
| Projects | `POST/GET/PUT/DELETE /api/projects` |
| Knowledge | `POST/GET/PUT/DELETE /api/knowledge`, `/api/knowledge/search`, `/api/knowledge/category/{c}` |
| Transactions | `POST/GET/DELETE /api/transactions`, `/api/transactions/date/{d}`, `/api/transactions/range`, `/api/transactions/type/{t}`, `/api/transactions/search`, `/api/transactions/summary`, `/api/transactions/summary/monthly/{y}/{m}`, `/api/transactions/summary/yearly/{y}` |

**Tech:** Java 17, Spring Boot 3.3, Spring Data JPA, H2, Bean Validation.

### 2. MCP Tool Server (`mcp-server/`)

Exposes all API endpoints as **28 MCP tools** consumable by any MCP-compatible AI agent.

Supports **stdio** (default) and **SSE** transports.

**Tools include:** `create_task`, `list_tasks`, `update_task`, `search_tasks`, `get_task_stats`, `create_project`, `list_projects`, `create_article`, `search_articles`, `create_transaction`, `list_transactions`, `get_transaction`, `get_transactions_by_date`, `get_transactions_by_range`, `get_transactions_by_type`, `search_transactions`, `get_transaction_summary`, `get_monthly_summary`, `get_yearly_summary`, and more.

### 3. Google ADK Agent System (`adk-agent/`)

Multi-agent hierarchy powered by Google ADK:

| Agent | Role | Tools |
|-------|------|-------|
| **root_agent** (Orchestrator) | Routes requests to sub-agents, multi-turn context | — |
| **transaction_manager** | Financial transactions with multi-turn conversation | 10 tools |
| **task_manager** | Task & project CRUD | 11 tools |
| **knowledge_expert** | Knowledge base management | 5 tools |
| **analyst** | Cross-domain analytics | 5 tools |

---

## Memory Architecture

### Short-Term Memory (Session State)

**Best choice: ADK's built-in `session.state` dictionary**

- Lives in-process as a Python dict
- Scoped to the current session (conversation)
- Accessible from all agents and tools via `ToolContext`
- Zero serialisation cost, automatic cleanup
- Used for: conversation context, tool outputs, intermediate results

### Long-Term Memory (Persistent Store)

**Best choice: JSON file store (`~/.adk_agent/long_term_memory.json`)**

- Persists across sessions and restarts
- Namespace-based organisation with tag-based search
- Stores: conversation summaries, user preferences, learned facts
- Upgradeable to SQLite, Redis, or a vector DB without changing agent code

### Context Caching

TTL-based cache stored in session state (`ctx_cache` key):
- Prevents redundant API calls within the same session
- LRU eviction when the cache is full
- Configurable TTL per entry (default: 10 minutes)
- Transparent `get_or_fetch(key, fetcher)` API

### Memory Flow

```
Session Start
  └── Load user preferences from Long-Term Memory
  └── Load recent conversation summaries from Long-Term Memory
  └── Initialise Short-Term Memory (empty)

During Conversation
  └── Tools write to session state via ToolContext
  └── Context Cache stores expensive API results
  └── Short-Term Memory tracks namespaced data

Session End
  └── Archive conversation summary to Long-Term Memory
  └── Persist any new user preferences
  └── Short-Term Memory + Context Cache discarded
```

---

## Multi-Turn Conversation Support

The system is designed for natural multi-turn conversations where users can drill down from overviews to specifics without repeating context.

### How It Works

Each tool writes structured metadata to `session.state` via `ToolContext`:

| State Key | Purpose | Example |
|-----------|---------|---------|
| `last_transactions` | Most recently fetched transaction list | Used when user says "show details for the first one" |
| `transaction_date_context` | Current date/range being explored | Used when user says "what about that month?" |
| `transaction_summary` | Latest credit/debit summary | Used when user asks "break it down by category" |
| `last_transaction_query` | Query metadata (type, filters, count) | Helps agent understand what user saw last |
| `transaction_turn_count` | Number of transaction-related turns | Tracks conversation depth |

### Conversation Flow

```
Turn 1: "Show my transactions"
  → list_all_transactions()
  → state["last_transactions"] = [30 transactions]
  → state["last_transaction_query"] = {type: "list_all", count: 30}

Turn 2: "Show details for May 15th"
  → get_transactions_by_date("2025-05-15")
  → state["last_transactions"] = [2 transactions on that date]
  → state["transaction_date_context"] = {type: "single_date", date: "2025-05-15"}

Turn 3: "What's the total credit/debit for this month?"
  → get_monthly_transaction_summary(2025, 5)
  → state["transaction_summary"] = {totalCredit: 10700, totalDebit: 2607.28, ...}

Turn 4: "And for the full year?"
  → get_yearly_transaction_summary(2025)  # uses year from date context
  → state["transaction_summary"] = {totalCredit: 25900, ...}
```

The root orchestrator checks `last_transaction_query` and `transaction_date_context` to route follow-up questions to the correct sub-agent without the user needing to re-specify the domain.

---

## Tool Context

`ToolContext` is the primary mechanism for tools to interact with the agent runtime. See [`adk-agent/docs/TOOL_CONTEXT_GUIDE.md`](adk-agent/docs/TOOL_CONTEXT_GUIDE.md) for the full guide.

**Key capabilities:**
- `tool_context.state` — read/write session state (shared across all agents)
- Cross-agent communication via shared state keys
- Integration with context caching

**Example:**
```python
from google.adk.tools import ToolContext

def create_task(title: str, tool_context: ToolContext | None = None) -> dict:
    result = httpx.post(f"{API}/api/tasks", json={"title": title}).json()

    if tool_context:
        tool_context.state["last_action"] = f"Created task '{title}'"
        recent = tool_context.state.get("recent_tasks", [])
        recent.append({"id": result["id"], "title": title})
        tool_context.state["recent_tasks"] = recent[-20:]

    return result
```

---

## In-Memory Session Service

Uses Google ADK's `InMemorySessionService` wrapped by `SessionManager`:

```python
from agent.session import SessionManager

mgr = SessionManager()
session = await mgr.create_session(user_id="user1")

# Session state is pre-populated with:
# - user_preferences (from long-term memory)
# - past_conversations (recent summaries)

# On close, the session summary is archived to long-term memory
await mgr.close_session(session.id, summary="User created 3 tasks")
```

**Why in-memory?**
- Fastest option, no external infrastructure
- Ideal for development and single-node deployments
- Long-term persistence handled separately by `LongTermMemory`

---

## Quick Start

### Prerequisites
- Java 17+
- Maven 3.8+
- Python 3.11+
- `GOOGLE_API_KEY` environment variable (Gemini API key)

### 1. Start the Spring API

```bash
cd spring-api
mvn spring-boot:run
```

The API will be available at `http://localhost:8080`. Visit `http://localhost:8080/h2-console` for the database console.

### 2. (Optional) Start the MCP Server

```bash
cd mcp-server
pip install -r requirements.txt

# stdio mode (for MCP clients)
python mcp_server.py

# SSE mode (for HTTP-based clients)
python mcp_server.py --transport sse --port 8000
```

### 3. Run the ADK Agent

```bash
cd adk-agent
pip install -r requirements.txt
export GOOGLE_API_KEY="your-gemini-api-key"
python main.py
```

### 4. Chat with the Agent

#### Multi-Turn Transaction Conversation (Primary Use Case)

```
You: Show my transactions
Agent: Here are your 30 transactions:
       | Date       | Type   | Amount    | Description          | Counterparty    |
       |------------|--------|-----------|----------------------|-----------------|
       | 2025-05-27 | DEBIT  | $28.50    | Coffee shop          | Starbucks       |
       | 2025-05-25 | CREDIT | $300.00   | Bonus payout         | Acme Corp       |
       | 2025-05-25 | DEBIT  | $49.99    | Gym membership       | Planet Fitness  |
       | ...        | ...    | ...       | ...                  | ...             |
       Would you like to see details for a specific date or a monthly summary?

You: Show me the transactions on May 15th
Agent: Found 2 transactions on 2025-05-15:
       | Type   | Amount  | Description    | Counterparty   |
       |--------|---------|----------------|----------------|
       | DEBIT  | $200.00 | Car insurance  | Geico          |
       | DEBIT  | $95.00  | Dinner out     | Italian Bistro |
       Total spent on May 15th: $295.00

You: What's my total credit and debit for May?
Agent: Summary for May 2025:
       Total Credit: $10,700.00
       Total Debit:  $2,607.28
       Net Balance:  +$8,092.72

       Top spending categories:
       - Housing: $1,200.00
       - Travel: $500.00
       - Groceries: $195.50

You: How about for the full year?
Agent: Summary for 2025:
       Total Credit: $25,900.00
       Total Debit:  $5,652.28
       Net Balance:  +$20,247.72
```

#### Task & Project Management

```
You: Create a project called "Website Redesign"
Agent: I've created the project "Website Redesign" (ID: 1).

You: Add three tasks: Design mockups, Implement frontend, Write tests
Agent: Done! I've created 3 tasks in the Website Redesign project...

You: Show me a project report
Agent: Here's the report for Website Redesign:
       - Total tasks: 3, All in TODO status
       - Completion rate: 0%
```

---

## Project Structure

```
├── spring-api/                     # Java Spring Boot REST API
│   ├── pom.xml
│   └── src/main/java/com/example/api/
│       ├── ApiApplication.java
│       ├── config/DataSeeder.java   # Seeds 30 sample transactions
│       ├── controller/             # REST controllers (incl. TransactionController)
│       ├── dto/                    # Request DTOs (incl. TransactionDTO)
│       ├── model/                  # JPA entities (incl. Transaction)
│       ├── repository/             # Spring Data repositories (incl. TransactionRepository)
│       └── service/                # Business logic (incl. TransactionService)
├── mcp-server/                     # MCP Tool Server
│   ├── api_client.py               # HTTP client for Spring API
│   ├── mcp_server.py               # MCP server with 28 tools
│   └── requirements.txt
├── adk-agent/                      # Google ADK Multi-Agent System
│   ├── main.py                     # Interactive CLI runner
│   ├── requirements.txt
│   ├── agent/
│   │   ├── __init__.py             # Exports root_agent
│   │   ├── root_agent.py           # Orchestrator / Supervisor
│   │   ├── sub_agents/
│   │   │   ├── transaction_agent.py  # Multi-turn transaction conversations
│   │   │   ├── task_manager_agent.py
│   │   │   ├── knowledge_expert_agent.py
│   │   │   └── analyst_agent.py
│   │   ├── tools/
│   │   │   ├── transaction_tools.py # Transaction tools with session state
│   │   │   ├── task_tools.py       # Task CRUD with ToolContext
│   │   │   ├── knowledge_tools.py  # Knowledge base tools
│   │   │   ├── project_tools.py    # Project management tools
│   │   │   └── analysis_tools.py   # Analytics tools
│   │   ├── memory/
│   │   │   ├── short_term_memory.py  # Session-scoped memory
│   │   │   └── long_term_memory.py   # Persistent JSON store
│   │   ├── session/
│   │   │   └── session_manager.py  # InMemorySessionService wrapper
│   │   └── context/
│   │       └── context_cache.py    # TTL-based context cache
│   └── docs/
│       └── TOOL_CONTEXT_GUIDE.md   # Comprehensive ToolContext guide
└── README.md
```

## License

MIT
