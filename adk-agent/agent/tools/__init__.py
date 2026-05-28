"""MCP-backed tools that call the Spring Boot API via HTTP."""

from .task_tools import (
    create_task,
    list_tasks,
    get_task,
    update_task,
    delete_task,
    search_tasks,
    get_tasks_by_status,
    get_task_stats,
)
from .knowledge_tools import (
    create_article,
    list_articles,
    get_article,
    search_articles,
    get_articles_by_category,
)
from .project_tools import (
    create_project,
    list_projects,
    get_project,
)
from .analysis_tools import (
    generate_project_report,
    compare_workloads,
)

__all__ = [
    "create_task", "list_tasks", "get_task", "update_task", "delete_task",
    "search_tasks", "get_tasks_by_status", "get_task_stats",
    "create_article", "list_articles", "get_article",
    "search_articles", "get_articles_by_category",
    "create_project", "list_projects", "get_project",
    "generate_project_report", "compare_workloads",
]
