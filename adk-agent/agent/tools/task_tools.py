"""
Task management tools.

Each function receives a ``ToolContext`` from Google ADK, which provides
access to session state (short-term memory) and other runtime metadata.
See ``adk-agent/docs/TOOL_CONTEXT_GUIDE.md`` for a full explanation.
"""

import json
import httpx
from google.adk.tools import ToolContext

API_BASE = "http://localhost:8080"


def create_task(
    title: str,
    description: str = "",
    priority: str = "MEDIUM",
    assignee: str = "",
    project_id: int | None = None,
    tool_context: ToolContext | None = None,
) -> dict:
    """Create a new task and return it.

    Args:
        title: Task title (required).
        description: Detailed description.
        priority: One of LOW, MEDIUM, HIGH, CRITICAL.
        assignee: Person assigned.
        project_id: Optional project ID to associate with.
        tool_context: Injected by ADK – gives access to session state.
    """
    payload = {"title": title, "description": description, "priority": priority}
    if assignee:
        payload["assignee"] = assignee
    if project_id is not None:
        payload["projectId"] = project_id

    resp = httpx.post(f"{API_BASE}/api/tasks", json=payload, timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        # Store in short-term memory via session state
        state = tool_context.state
        recent = state.get("recent_tasks", [])
        recent.append({"id": result["id"], "title": title, "action": "created"})
        state["recent_tasks"] = recent[-20:]  # keep last 20
        state["last_action"] = f"Created task '{title}' (id={result['id']})"

    return result


def list_tasks(tool_context: ToolContext | None = None) -> list[dict]:
    """List all tasks."""
    resp = httpx.get(f"{API_BASE}/api/tasks", timeout=30)
    resp.raise_for_status()
    tasks = resp.json()

    if tool_context:
        tool_context.state["task_count"] = len(tasks)
        tool_context.state["last_action"] = f"Listed {len(tasks)} tasks"

    return tasks


def get_task(task_id: int, tool_context: ToolContext | None = None) -> dict:
    """Retrieve a task by its ID."""
    resp = httpx.get(f"{API_BASE}/api/tasks/{task_id}", timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        tool_context.state["last_viewed_task"] = result
        tool_context.state["last_action"] = f"Viewed task {task_id}"

    return result


def update_task(
    task_id: int,
    title: str | None = None,
    description: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    assignee: str | None = None,
    tool_context: ToolContext | None = None,
) -> dict:
    """Update an existing task. Only provided fields are changed."""
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    if status is not None:
        payload["status"] = status
    if priority is not None:
        payload["priority"] = priority
    if assignee is not None:
        payload["assignee"] = assignee

    resp = httpx.put(f"{API_BASE}/api/tasks/{task_id}", json=payload, timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_action"] = f"Updated task {task_id}: {json.dumps(payload)}"
        history = state.get("update_history", [])
        history.append({"task_id": task_id, "changes": payload})
        state["update_history"] = history[-50:]

    return result


def delete_task(task_id: int, tool_context: ToolContext | None = None) -> str:
    """Delete a task by ID."""
    resp = httpx.delete(f"{API_BASE}/api/tasks/{task_id}", timeout=30)
    resp.raise_for_status()

    if tool_context:
        tool_context.state["last_action"] = f"Deleted task {task_id}"

    return f"Task {task_id} deleted successfully"


def search_tasks(keyword: str, tool_context: ToolContext | None = None) -> list[dict]:
    """Search tasks by keyword in title or description."""
    resp = httpx.get(f"{API_BASE}/api/tasks/search", params={"keyword": keyword}, timeout=30)
    resp.raise_for_status()
    results = resp.json()

    if tool_context:
        tool_context.state["last_search"] = {"type": "tasks", "keyword": keyword, "count": len(results)}
        tool_context.state["last_action"] = f"Searched tasks for '{keyword}': {len(results)} results"

    return results


def get_tasks_by_status(status: str, tool_context: ToolContext | None = None) -> list[dict]:
    """Get all tasks with a specific status (TODO, IN_PROGRESS, IN_REVIEW, DONE, CANCELLED)."""
    resp = httpx.get(f"{API_BASE}/api/tasks/status/{status.upper()}", timeout=30)
    resp.raise_for_status()
    return resp.json()


def get_task_stats(tool_context: ToolContext | None = None) -> dict:
    """Get task statistics grouped by status."""
    resp = httpx.get(f"{API_BASE}/api/tasks/stats", timeout=30)
    resp.raise_for_status()
    stats = resp.json()

    if tool_context:
        tool_context.state["task_stats"] = stats
        tool_context.state["last_action"] = "Retrieved task statistics"

    return stats
