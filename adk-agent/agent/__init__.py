"""
Google ADK Multi-Agent System
==============================
Root package that exports the root orchestrator agent.

The agent hierarchy:
    root_agent (Orchestrator / Supervisor)
    ├── transaction_agent      – financial transaction management (multi-turn)
    ├── task_manager_agent     – CRUD operations on tasks & projects
    ├── knowledge_expert_agent – knowledge-base search & management
    └── analyst_agent          – cross-domain analytics & reporting
"""

from .root_agent import root_agent

__all__ = ["root_agent"]
