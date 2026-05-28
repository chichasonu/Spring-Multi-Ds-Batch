"""
Task Manager Sub-Agent
======================
Handles all task and project CRUD operations.

This agent is delegated to by the root orchestrator whenever the user's
request involves creating, updating, listing, or searching tasks and
projects.

Tool Context usage
------------------
Every tool function accepts an optional ``tool_context: ToolContext``
parameter. When ADK invokes the tool it automatically injects the
context, giving the tool access to:
  - ``tool_context.state`` – the session state dict (short-term memory)
  - ``tool_context.actions`` – ability to skip summarisation, transfer
    to another agent, etc.

The task tools use ``tool_context.state`` to record ``recent_tasks``,
``last_action``, and ``update_history`` so downstream agents (e.g. the
analyst) can reason over what was done without re-fetching from the API.
"""

from google.adk.agents import LlmAgent

from ..tools.task_tools import (
    create_task,
    list_tasks,
    get_task,
    update_task,
    delete_task,
    search_tasks,
    get_tasks_by_status,
    get_task_stats,
)
from ..tools.project_tools import create_project, list_projects, get_project

task_manager_agent = LlmAgent(
    name="task_manager",
    model="gemini-2.0-flash",
    description=(
        "Manages tasks and projects. Handles creating, updating, listing, "
        "deleting, and searching tasks. Also manages project lifecycle."
    ),
    instruction="""You are the Task Manager agent. Your responsibility is to help
users manage their tasks and projects efficiently.

CAPABILITIES:
- Create, update, delete, and search tasks
- Filter tasks by status, priority, or assignee
- Create and list projects
- Provide task statistics

GUIDELINES:
1. When creating tasks, always confirm the title and ask for priority if not specified.
2. When updating tasks, show the current state before and after the change.
3. Use task statistics to provide helpful summaries when asked.
4. Reference project context when tasks are project-scoped.
5. Track your actions in session state via tool_context for the analyst agent.

TOOL CONTEXT:
You have access to ToolContext through your tools. Each tool automatically
records what it did in session state (e.g. recent_tasks, last_action).
This allows the analyst agent to review your work without re-fetching data.
""",
    tools=[
        create_task,
        list_tasks,
        get_task,
        update_task,
        delete_task,
        search_tasks,
        get_tasks_by_status,
        get_task_stats,
        create_project,
        list_projects,
        get_project,
    ],
)
