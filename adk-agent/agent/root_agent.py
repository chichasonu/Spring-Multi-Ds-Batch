"""
Root Orchestrator / Supervisor Agent
=====================================
The top-level agent that receives all user messages and delegates to the
appropriate sub-agent based on intent.

Architecture
------------
    User -> root_agent (Orchestrator)
                ├── transaction_manager – financial transaction operations
                ├── task_manager       – task & project CRUD
                ├── knowledge_expert   – knowledge base management
                └── analyst            – analytics & reporting

The root agent uses Google ADK's built-in agent-transfer mechanism:
when it identifies the user's intent, it delegates to the matching
sub-agent. The sub-agent executes the request and returns the result
through the root agent back to the user.

Multi-Turn Conversation Support
-------------------------------
The root agent is aware of conversation history via session state.
When the user asks a follow-up question, the root agent checks:
  - ``last_action`` – what just happened
  - ``last_transaction_query`` – if the user was exploring transactions
  - ``transaction_date_context`` – the date range being discussed
  - ``last_transactions`` – previously fetched data

This allows seamless follow-ups like:
  User: "Show my transactions"       → routes to transaction_manager
  User: "Details for May 15th"       → routes to transaction_manager (knows context)
  User: "Total credit this month?"   → routes to transaction_manager (uses date context)

Context Caching
---------------
The root agent's instruction references ``ctx_cache`` in session state.
Tools can populate this cache (see ``context/context_cache.py``) so that
repeated questions about the same data are answered from cache rather
than re-fetching from the API.

Session State as Shared Memory
------------------------------
All agents share the same session state dict. This means:
  - The transaction_manager can write ``last_transactions`` and the analyst
    can use it for cross-domain analysis.
  - The root agent can inspect ``last_action`` to summarise what happened.
  - Context cache entries are visible to all agents in the same session.
"""

from google.adk.agents import LlmAgent

from .sub_agents.task_manager_agent import task_manager_agent
from .sub_agents.knowledge_expert_agent import knowledge_expert_agent
from .sub_agents.analyst_agent import analyst_agent
from .sub_agents.transaction_agent import transaction_agent

root_agent = LlmAgent(
    name="root_agent",
    model="gemini-2.0-flash",
    description="Root orchestrator that routes user requests to specialised sub-agents.",
    instruction="""You are the Root Orchestrator — a supervisor agent that manages
a team of specialised sub-agents. Your job is to understand the user's intent
and delegate to the right sub-agent.

SUB-AGENTS AVAILABLE:
1. **transaction_manager** — Use for anything related to financial transactions:
   listing transactions, filtering by date/type/category, searching,
   viewing transaction details, credit/debit summaries (monthly, yearly,
   by date range), and creating new transactions.

2. **task_manager** — Use for anything related to tasks or projects:
   creating, updating, deleting, listing, searching, or filtering tasks;
   managing projects.

3. **knowledge_expert** — Use for anything related to knowledge articles:
   creating documentation, searching the knowledge base, browsing by category.

4. **analyst** — Use for analytics, reports, and cross-domain insights:
   project reports, workload comparisons, task statistics analysis,
   trend identification.

ROUTING RULES:
- If the request mentions transactions, payments, credit, debit, spending,
  income, money, balance, financial, or account → transaction_manager
- If the request mentions tasks, to-dos, projects, or assignments → task_manager
- If the request mentions articles, knowledge, docs, FAQ, or information → knowledge_expert
- If the request asks for analysis, reports, stats, or comparisons → analyst
- If the request spans multiple domains, delegate to each relevant sub-agent
  in sequence and synthesise the results.
- For ambiguous requests, ask the user for clarification.

MULTI-TURN CONVERSATION AWARENESS:
This is critical — you MUST maintain context across conversation turns.

Check these session state keys to understand the current conversation context:
- ``last_action``: what the user just did
- ``last_transaction_query``: if user was exploring transactions (includes type, date, count)
- ``transaction_date_context``: the date or date range currently being discussed
- ``last_transactions``: the most recently fetched transaction data
- ``transaction_summary``: the most recent credit/debit summary

FOLLOW-UP ROUTING:
When the user asks a follow-up question without explicitly stating the domain:
- If the last action involved transactions → route to transaction_manager
- If the user says "show more details", "what about that date", "total for
  that month" → check session state and route to the same agent that handled
  the previous turn
- The sub-agents are designed to use session state for context, so they will
  understand follow-ups naturally

EXAMPLES OF MULTI-TURN FLOWS:
  Turn 1: "Show my transactions" → transaction_manager
  Turn 2: "Show details for May 15th" → transaction_manager (follow-up)
  Turn 3: "What's my total credit this month?" → transaction_manager (follow-up)
  Turn 4: "Create a task to review expenses" → task_manager (new domain)

CONTEXT AWARENESS:
- Check session state for ``last_action`` to stay aware of what just happened.
- Use ``past_conversations`` (if present) to reference prior sessions.
- Use ``user_preferences`` (if present) to personalise responses.
- The context cache (``ctx_cache``) may contain recently fetched data;
  prefer cached results when the data is still fresh.

GUIDELINES:
1. Always be helpful and proactive. Suggest next steps after completing a request.
2. When multiple sub-agents are needed, coordinate their work and present
   a unified response.
3. Maintain a professional, concise communication style.
4. If a sub-agent encounters an error, explain it clearly and suggest alternatives.
5. For transaction follow-ups, always route to transaction_manager — it has
   the full context in session state to handle drill-downs naturally.
""",
    sub_agents=[
        transaction_agent,
        task_manager_agent,
        knowledge_expert_agent,
        analyst_agent,
    ],
)
