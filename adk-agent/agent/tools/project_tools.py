"""Project management tools backed by the Spring API."""

import httpx
from google.adk.tools import ToolContext

API_BASE = "http://localhost:8080"


def create_project(
    name: str,
    description: str = "",
    tool_context: ToolContext | None = None,
) -> dict:
    """Create a new project.

    Args:
        name: Project name (must be unique).
        description: Project description.
        tool_context: ADK-injected context for session state.
    """
    resp = httpx.post(f"{API_BASE}/api/projects",
                      json={"name": name, "description": description}, timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        tool_context.state["last_action"] = f"Created project '{name}' (id={result['id']})"

    return result


def list_projects(tool_context: ToolContext | None = None) -> list[dict]:
    """List all projects."""
    resp = httpx.get(f"{API_BASE}/api/projects", timeout=30)
    resp.raise_for_status()
    projects = resp.json()

    if tool_context:
        tool_context.state["project_count"] = len(projects)
        tool_context.state["last_action"] = f"Listed {len(projects)} projects"

    return projects


def get_project(project_id: int, tool_context: ToolContext | None = None) -> dict:
    """Get a single project by ID."""
    resp = httpx.get(f"{API_BASE}/api/projects/{project_id}", timeout=30)
    resp.raise_for_status()
    return resp.json()
