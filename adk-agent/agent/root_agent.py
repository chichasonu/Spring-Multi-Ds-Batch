"""
Root Orchestrator / Supervisor Agent
=====================================
The top-level agent that receives all user messages and delegates to the
appropriate sub-agent based on intent.

Architecture
------------
    User ─► root_agent (Orchestrator)
                ├── task_manager     – task & project CRUD
                ├── knowledge_expert – knowledge base management
                └── analyst          – analytics & reporting

The root agent uses Google ADK's built-in agent-transfer mechanism:
when it identifies the user's intent, it delegates to the matching
sub-agent. The sub-agent executes the request and returns the result
through the root agent back to the user.

Context Caching
---------------
The root agent's instruction references ``ctx_cache`` in session state.
Tools can populate this cache (see ``context/context_cache.py``) so that
repeated questions about the same data are answered from cache rather
than re-fetching from the API.

Session State as Shared Memory
------------------------------
All agents share the same session state dict. This means:
  - The task_manager can write ``recent_tasks`` and the analyst can read it.
  - The root agent can inspect ``last_action`` to summarise what happened.
  - Context cache entries are visible to all agents in the same session.
"""

from google.adk.agents import LlmAgent

from .sub_agents.task_manager_agent import task_manager_agent
from .sub_agents.knowledge_expert_agent import knowledge_expert_agent
from .sub_agents.analyst_agent import analyst_agent

root_agent = LlmAgent(
    name="root_agent",
    model="gemini-2.0-flash",
    description="Root orchestrator that routes user requests to specialised sub-agents.",
    instruction="""You are the Root Orchestrator — a supervisor agent that manages
a team of specialised sub-agents. Your job is to understand the user's intent
and delegate to the right sub-agent.

SUB-AGENTS AVAILABLE:
1. **task_manager** — Use for anything related to tasks or projects:
   creating, updating, deleting, listing, searching, or filtering tasks;
   managing projects.

2. **knowledge_expert** — Use for anything related to knowledge articles:
   creating documentation, searching the knowledge base, browsing by category.

3. **analyst** — Use for analytics, reports, and cross-domain insights:
   project reports, workload comparisons, task statistics analysis,
   trend identification.

ROUTING RULES:
- If the request mentions tasks, to-dos, projects, or assignments → task_manager
- If the request mentions articles, knowledge, docs, FAQ, or information → knowledge_expert
- If the request asks for analysis, reports, stats, or comparisons → analyst
- If the request spans multiple domains, delegate to each relevant sub-agent
  in sequence and synthesise the results.
- For ambiguous requests, ask the user for clarification.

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
""",
    sub_agents=[
        task_manager_agent,
        knowledge_expert_agent,
        analyst_agent,
    ],
)
