"""Cross-domain analysis tools.

These tools aggregate data from both tasks and knowledge to produce
reports and insights. They demonstrate how ToolContext can carry
accumulated state across tool calls within the same turn.
"""

import httpx
from google.adk.tools import ToolContext

API_BASE = "http://localhost:8080"


def generate_project_report(
    project_id: int,
    tool_context: ToolContext | None = None,
) -> dict:
    """Generate a comprehensive report for a project.

    Combines task stats, knowledge articles, and session history into
    a single report dict. Uses ToolContext to store the report in
    session state for downstream sub-agents to consume.

    Args:
        project_id: The project to report on.
        tool_context: ADK-injected context.
    """
    project = httpx.get(f"{API_BASE}/api/projects/{project_id}", timeout=30).json()
    all_tasks = httpx.get(f"{API_BASE}/api/tasks", timeout=30).json()
    project_tasks = [t for t in all_tasks if t.get("project", {}) and
                     t["project"].get("id") == project_id]

    status_counts: dict[str, int] = {}
    for t in project_tasks:
        s = t.get("status", "UNKNOWN")
        status_counts[s] = status_counts.get(s, 0) + 1

    total = len(project_tasks)
    done = status_counts.get("DONE", 0)

    report = {
        "project": project.get("name", ""),
        "description": project.get("description", ""),
        "total_tasks": total,
        "status_breakdown": status_counts,
        "completion_rate": f"{(done / total * 100):.1f}%" if total else "N/A",
        "assignees": list({t.get("assignee", "") for t in project_tasks if t.get("assignee")}),
    }

    if tool_context:
        tool_context.state["last_report"] = report
        tool_context.state["last_action"] = f"Generated report for project {project_id}"

    return report


def compare_workloads(tool_context: ToolContext | None = None) -> dict:
    """Compare task workloads across all assignees.

    Returns a mapping of assignee -> {total, by_status, by_priority}.
    Stores results in session state for the analyst agent.
    """
    all_tasks = httpx.get(f"{API_BASE}/api/tasks", timeout=30).json()

    workloads: dict[str, dict] = {}
    for t in all_tasks:
        assignee = t.get("assignee") or "Unassigned"
        if assignee not in workloads:
            workloads[assignee] = {"total": 0, "by_status": {}, "by_priority": {}}
        w = workloads[assignee]
        w["total"] += 1
        s = t.get("status", "UNKNOWN")
        w["by_status"][s] = w["by_status"].get(s, 0) + 1
        p = t.get("priority", "UNKNOWN")
        w["by_priority"][p] = w["by_priority"].get(p, 0) + 1

    if tool_context:
        tool_context.state["workload_comparison"] = workloads
        tool_context.state["last_action"] = "Compared workloads across assignees"

    return workloads
