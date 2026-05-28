"""
In-Memory Session Service Management
=====================================
Uses Google ADK's ``InMemorySessionService`` to manage session lifecycle.

This module provides a ``SessionManager`` that:
  1. Wraps ``InMemorySessionService`` for creating / retrieving sessions.
  2. Attaches a ``ShortTermMemory`` helper to every session.
  3. Optionally archives session summaries into ``LongTermMemory`` on close.
  4. Supports multiple concurrent sessions (e.g. different users/channels).

Why in-memory?
--------------
- Fastest option for development & single-node deployments.
- No external infrastructure required.
- Sessions are lost on restart, which is fine for transient state;
  long-term facts are persisted separately via ``LongTermMemory``.
"""

from __future__ import annotations

import uuid
from typing import Any

from google.adk.sessions import InMemorySessionService, Session

from ..memory.short_term_memory import ShortTermMemory
from ..memory.long_term_memory import LongTermMemory

APP_NAME = "knowledge_task_agent"
DEFAULT_USER_ID = "default_user"


class SessionManager:
    """High-level session lifecycle manager."""

    def __init__(self, long_term_memory: LongTermMemory | None = None):
        self.service = InMemorySessionService()
        self.ltm = long_term_memory or LongTermMemory()
        self._sessions: dict[str, Session] = {}

    async def create_session(
        self,
        user_id: str = DEFAULT_USER_ID,
        initial_state: dict[str, Any] | None = None,
    ) -> Session:
        """Create a new session with optional initial state."""
        session_id = str(uuid.uuid4())

        # Hydrate state with long-term preferences
        state = dict(initial_state or {})
        prefs = self.ltm.get_user_preferences()
        if prefs:
            state["user_preferences"] = prefs

        # Inject recent conversation history from long-term memory
        recent_history = self.ltm.recall("conversation_history", limit=5)
        if recent_history:
            state["past_conversations"] = [
                {"summary": h["content"], "timestamp": h["timestamp"]}
                for h in recent_history
            ]

        session = await self.service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id,
            state=state,
        )
        self._sessions[session_id] = session
        return session

    async def get_session(self, session_id: str,
                          user_id: str = DEFAULT_USER_ID) -> Session | None:
        """Retrieve an existing session."""
        return await self.service.get_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id,
        )

    async def close_session(self, session_id: str,
                            summary: str = "") -> None:
        """Archive session and release resources.

        If a summary is provided it is stored in long-term memory so the
        agent remembers what happened in future sessions.
        """
        session = self._sessions.pop(session_id, None)
        if session and summary:
            stm = ShortTermMemory(session.state)
            key_facts = []
            conv = stm.get_conversation_summary()
            for ns, data in conv.items():
                if isinstance(data, dict):
                    key_facts.extend(f"{ns}.{k}" for k in list(data.keys())[:5])
            self.ltm.store_conversation_summary(
                session_id=session_id,
                summary=summary,
                key_facts=key_facts,
            )

    def get_short_term_memory(self, session: Session) -> ShortTermMemory:
        """Return a ShortTermMemory view for the given session."""
        return ShortTermMemory(session.state)

    @property
    def active_session_ids(self) -> list[str]:
        return list(self._sessions.keys())
