"""
ADK Agent Runner
=================
Interactive CLI to chat with the multi-agent system.

Prerequisites:
  1. Start the Spring Boot API:  cd spring-api && mvn spring-boot:run
  2. Set GOOGLE_API_KEY env var with a valid Gemini API key.
  3. Run:  python main.py

The runner creates an in-memory session, wires up short-term and long-term
memory, and streams agent responses to the terminal.
"""

import asyncio
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent import root_agent
from agent.session.session_manager import SessionManager
from agent.memory.long_term_memory import LongTermMemory

APP_NAME = "knowledge_task_agent"
USER_ID = "interactive_user"


async def main() -> None:
    # ── Initialise memory & session ────────────────────────────────
    ltm = LongTermMemory()
    session_mgr = SessionManager(long_term_memory=ltm)
    session = await session_mgr.create_session(user_id=USER_ID)

    # ── Create the ADK Runner ─────────────────────────────────────
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_mgr.service,
    )

    print("=" * 60)
    print(" Knowledge & Task Management — Multi-Agent System")
    print(" Type 'quit' to exit, 'memory' to view session state")
    print("=" * 60)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            break
        if user_input.lower() == "memory":
            stm = session_mgr.get_short_term_memory(session)
            print("\n--- Short-Term Memory ---")
            for ns, data in stm.get_conversation_summary().items():
                print(f"  [{ns}] {data}")
            print("--- End ---\n")
            continue

        content = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)],
        )

        print("\nAgent: ", end="", flush=True)
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=session.id,
            new_message=content,
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(part.text, end="", flush=True)
        print()

    # ── Teardown ──────────────────────────────────────────────────
    summary = session.state.get("last_action", "Session ended")
    await session_mgr.close_session(session.id, summary=summary)
    print("\nSession archived. Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())
