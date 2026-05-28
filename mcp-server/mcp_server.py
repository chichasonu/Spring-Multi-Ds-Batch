"""
MCP (Model Context Protocol) Tool Server
=========================================
Exposes the Spring Boot Knowledge & Task Management API as MCP tools
that can be consumed by AI agents (including Google ADK agents).

Run:
    python mcp_server.py                     # stdio transport (default)
    python mcp_server.py --transport sse     # SSE transport on port 8000
"""

import argparse
import json
import logging
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from api_client import ApiClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

server = Server("knowledge-task-mcp")
client = ApiClient()

# ── Helper ────────────────────────────────────────────────────────────

def _json_result(data: Any) -> list[TextContent]:
    return [TextContent(type="text", text=json.dumps(data, indent=2, default=str))]


# ── Tool Definitions ──────────────────────────────────────────────────

TOOLS: list[Tool] = [
    # Task tools
    Tool(
        name="create_task",
        description="Create a new task. Returns the created task with its ID.",
        inputSchema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Task title (required)"},
                "description": {"type": "string", "description": "Task details"},
                "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                             "description": "Task priority, default MEDIUM"},
                "assignee": {"type": "string", "description": "Person assigned to the task"},
                "project_id": {"type": "integer", "description": "ID of the project this task belongs to"},
            },
            "required": ["title"],
        },
    ),
    Tool(
        name="list_tasks",
        description="List all tasks in the system.",
        inputSchema={"type": "object", "properties": {}},
    ),
    Tool(
        name="get_task",
        description="Get a single task by its ID.",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID"}},
            "required": ["task_id"],
        },
    ),
    Tool(
        name="update_task",
        description="Update fields on an existing task (title, description, status, priority, assignee).",
        inputSchema={
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "Task ID to update"},
                "title": {"type": "string"},
                "description": {"type": "string"},
                "status": {"type": "string", "enum": ["TODO", "IN_PROGRESS", "IN_REVIEW", "DONE", "CANCELLED"]},
                "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "CRITICAL"]},
                "assignee": {"type": "string"},
            },
            "required": ["task_id"],
        },
    ),
    Tool(
        name="delete_task",
        description="Delete a task by ID.",
        inputSchema={
            "type": "object",
            "properties": {"task_id": {"type": "integer", "description": "Task ID to delete"}},
            "required": ["task_id"],
        },
    ),
    Tool(
        name="search_tasks",
        description="Search tasks by keyword in title or description.",
        inputSchema={
            "type": "object",
            "properties": {"keyword": {"type": "string", "description": "Search keyword"}},
            "required": ["keyword"],
        },
    ),
    Tool(
        name="get_tasks_by_status",
        description="Get all tasks with a specific status.",
        inputSchema={
            "type": "object",
            "properties": {"status": {"type": "string",
                                      "enum": ["TODO", "IN_PROGRESS", "IN_REVIEW", "DONE", "CANCELLED"]}},
            "required": ["status"],
        },
    ),
    Tool(
        name="get_task_stats",
        description="Get task count statistics grouped by status.",
        inputSchema={"type": "object", "properties": {}},
    ),
    # Project tools
    Tool(
        name="create_project",
        description="Create a new project.",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Project name (required)"},
                "description": {"type": "string", "description": "Project description"},
            },
            "required": ["name"],
        },
    ),
    Tool(
        name="list_projects",
        description="List all projects.",
        inputSchema={"type": "object", "properties": {}},
    ),
    Tool(
        name="get_project",
        description="Get a single project by its ID.",
        inputSchema={
            "type": "object",
            "properties": {"project_id": {"type": "integer", "description": "Project ID"}},
            "required": ["project_id"],
        },
    ),
    # Knowledge tools
    Tool(
        name="create_article",
        description="Create a knowledge-base article.",
        inputSchema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Article title"},
                "content": {"type": "string", "description": "Article body"},
                "category": {"type": "string", "description": "Category label"},
                "tags": {"type": "string", "description": "Comma-separated tags"},
                "author": {"type": "string", "description": "Author name"},
            },
            "required": ["title", "content", "category"],
        },
    ),
    Tool(
        name="list_articles",
        description="List all knowledge-base articles.",
        inputSchema={"type": "object", "properties": {}},
    ),
    Tool(
        name="get_article",
        description="Get a knowledge-base article by ID.",
        inputSchema={
            "type": "object",
            "properties": {"article_id": {"type": "integer", "description": "Article ID"}},
            "required": ["article_id"],
        },
    ),
    Tool(
        name="search_articles",
        description="Search knowledge articles by keyword.",
        inputSchema={
            "type": "object",
            "properties": {"keyword": {"type": "string", "description": "Search keyword"}},
            "required": ["keyword"],
        },
    ),
    Tool(
        name="get_articles_by_category",
        description="Get all articles in a specific category.",
        inputSchema={
            "type": "object",
            "properties": {"category": {"type": "string", "description": "Category name"}},
            "required": ["category"],
        },
    ),
    # Transaction tools
    Tool(
        name="create_transaction",
        description="Create a new financial transaction (CREDIT or DEBIT).",
        inputSchema={
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": ["CREDIT", "DEBIT"], "description": "Transaction type"},
                "amount": {"type": "number", "description": "Transaction amount"},
                "description": {"type": "string", "description": "Transaction description"},
                "category": {"type": "string", "description": "Category (e.g. Salary, Groceries)"},
                "transaction_date": {"type": "string", "description": "Date in yyyy-MM-dd format"},
                "counterparty": {"type": "string", "description": "Other party in the transaction"},
                "account_id": {"type": "string", "description": "Account identifier"},
                "currency": {"type": "string", "description": "Currency code (default USD)"},
            },
            "required": ["type", "amount", "description", "category", "transaction_date"],
        },
    ),
    Tool(
        name="list_transactions",
        description="List all transactions.",
        inputSchema={"type": "object", "properties": {}},
    ),
    Tool(
        name="get_transaction",
        description="Get a single transaction by ID.",
        inputSchema={
            "type": "object",
            "properties": {"transaction_id": {"type": "integer", "description": "Transaction ID"}},
            "required": ["transaction_id"],
        },
    ),
    Tool(
        name="get_transactions_by_date",
        description="Get all transactions on a specific date.",
        inputSchema={
            "type": "object",
            "properties": {"date": {"type": "string", "description": "Date in yyyy-MM-dd format"}},
            "required": ["date"],
        },
    ),
    Tool(
        name="get_transactions_by_range",
        description="Get transactions within a date range.",
        inputSchema={
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "Start date yyyy-MM-dd"},
                "end_date": {"type": "string", "description": "End date yyyy-MM-dd"},
            },
            "required": ["start_date", "end_date"],
        },
    ),
    Tool(
        name="get_transactions_by_type",
        description="Get all CREDIT or all DEBIT transactions.",
        inputSchema={
            "type": "object",
            "properties": {"type": {"type": "string", "enum": ["CREDIT", "DEBIT"]}},
            "required": ["type"],
        },
    ),
    Tool(
        name="search_transactions",
        description="Search transactions by keyword in description or counterparty.",
        inputSchema={
            "type": "object",
            "properties": {"keyword": {"type": "string", "description": "Search keyword"}},
            "required": ["keyword"],
        },
    ),
    Tool(
        name="get_transaction_summary",
        description="Get total credit/debit summary for a date range.",
        inputSchema={
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "Start date yyyy-MM-dd"},
                "end_date": {"type": "string", "description": "End date yyyy-MM-dd"},
            },
            "required": ["start_date", "end_date"],
        },
    ),
    Tool(
        name="get_monthly_summary",
        description="Get total credit/debit summary for a specific month.",
        inputSchema={
            "type": "object",
            "properties": {
                "year": {"type": "integer", "description": "Year (e.g. 2025)"},
                "month": {"type": "integer", "description": "Month (1-12)"},
            },
            "required": ["year", "month"],
        },
    ),
    Tool(
        name="get_yearly_summary",
        description="Get total credit/debit summary for a full year.",
        inputSchema={
            "type": "object",
            "properties": {"year": {"type": "integer", "description": "Year (e.g. 2025)"}},
            "required": ["year"],
        },
    ),
]


@server.list_tools()
async def list_tools() -> list[Tool]:
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    try:
        match name:
            # Tasks
            case "create_task":
                return _json_result(client.create_task(**arguments))
            case "list_tasks":
                return _json_result(client.list_tasks())
            case "get_task":
                return _json_result(client.get_task(arguments["task_id"]))
            case "update_task":
                tid = arguments.pop("task_id")
                return _json_result(client.update_task(tid, **arguments))
            case "delete_task":
                return _json_result(client.delete_task(arguments["task_id"]))
            case "search_tasks":
                return _json_result(client.search_tasks(arguments["keyword"]))
            case "get_tasks_by_status":
                return _json_result(client.get_tasks_by_status(arguments["status"]))
            case "get_task_stats":
                return _json_result(client.get_task_stats())
            # Projects
            case "create_project":
                return _json_result(client.create_project(**arguments))
            case "list_projects":
                return _json_result(client.list_projects())
            case "get_project":
                return _json_result(client.get_project(arguments["project_id"]))
            # Knowledge
            case "create_article":
                return _json_result(client.create_article(**arguments))
            case "list_articles":
                return _json_result(client.list_articles())
            case "get_article":
                return _json_result(client.get_article(arguments["article_id"]))
            case "search_articles":
                return _json_result(client.search_articles(arguments["keyword"]))
            case "get_articles_by_category":
                return _json_result(client.get_articles_by_category(arguments["category"]))
            # Transactions
            case "create_transaction":
                return _json_result(client.create_transaction(**arguments))
            case "list_transactions":
                return _json_result(client.list_transactions())
            case "get_transaction":
                return _json_result(client.get_transaction(arguments["transaction_id"]))
            case "get_transactions_by_date":
                return _json_result(client.get_transactions_by_date(arguments["date"]))
            case "get_transactions_by_range":
                return _json_result(client.get_transactions_by_range(
                    arguments["start_date"], arguments["end_date"]))
            case "get_transactions_by_type":
                return _json_result(client.get_transactions_by_type(arguments["type"]))
            case "search_transactions":
                return _json_result(client.search_transactions(arguments["keyword"]))
            case "get_transaction_summary":
                return _json_result(client.get_transaction_summary(
                    arguments["start_date"], arguments["end_date"]))
            case "get_monthly_summary":
                return _json_result(client.get_monthly_summary(
                    arguments["year"], arguments["month"]))
            case "get_yearly_summary":
                return _json_result(client.get_yearly_summary(arguments["year"]))
            case _:
                return [TextContent(type="text", text=f"Unknown tool: {name}")]
    except Exception as e:
        logger.exception("Tool %s failed", name)
        return [TextContent(type="text", text=f"Error: {e}")]


# ── Entry point ───────────────────────────────────────────────────────

async def _run_stdio():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main():
    parser = argparse.ArgumentParser(description="MCP Tool Server for Knowledge & Task API")
    parser.add_argument("--transport", choices=["stdio", "sse"], default="stdio")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.transport == "sse":
        from mcp.server.sse import SseServerTransport
        from starlette.applications import Starlette
        from starlette.routing import Route, Mount
        import uvicorn

        sse = SseServerTransport("/messages/")

        async def handle_sse(request):
            async with sse.connect_sse(request.scope, request.receive, request._send) as streams:
                await server.run(streams[0], streams[1],
                                 server.create_initialization_options())

        app = Starlette(routes=[
            Route("/sse", endpoint=handle_sse),
            Mount("/messages/", app=sse.handle_post_message),
        ])
        uvicorn.run(app, host="0.0.0.0", port=args.port)
    else:
        import asyncio
        asyncio.run(_run_stdio())


if __name__ == "__main__":
    main()
