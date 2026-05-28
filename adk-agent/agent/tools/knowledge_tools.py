"""Knowledge-base tools backed by the Spring API."""

import httpx
from google.adk.tools import ToolContext

API_BASE = "http://localhost:8080"


def create_article(
    title: str,
    content: str,
    category: str,
    tags: str = "",
    author: str = "",
    tool_context: ToolContext | None = None,
) -> dict:
    """Create a knowledge-base article.

    Args:
        title: Article title.
        content: Article body text.
        category: Category label (e.g. "engineering", "onboarding").
        tags: Comma-separated tags.
        author: Author name.
        tool_context: Injected by ADK for session state access.
    """
    payload = {"title": title, "content": content, "category": category,
               "tags": tags, "author": author}
    resp = httpx.post(f"{API_BASE}/api/knowledge", json=payload, timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_action"] = f"Created article '{title}' (id={result['id']})"
        recent = state.get("recent_articles", [])
        recent.append({"id": result["id"], "title": title})
        state["recent_articles"] = recent[-20:]

    return result


def list_articles(tool_context: ToolContext | None = None) -> list[dict]:
    """List all knowledge articles."""
    resp = httpx.get(f"{API_BASE}/api/knowledge", timeout=30)
    resp.raise_for_status()
    articles = resp.json()

    if tool_context:
        tool_context.state["article_count"] = len(articles)
        tool_context.state["last_action"] = f"Listed {len(articles)} articles"

    return articles


def get_article(article_id: int, tool_context: ToolContext | None = None) -> dict:
    """Get a single knowledge article by ID."""
    resp = httpx.get(f"{API_BASE}/api/knowledge/{article_id}", timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        tool_context.state["last_viewed_article"] = result
        tool_context.state["last_action"] = f"Viewed article {article_id}"

    return result


def search_articles(keyword: str, tool_context: ToolContext | None = None) -> list[dict]:
    """Search articles by keyword in title, content, or tags."""
    resp = httpx.get(f"{API_BASE}/api/knowledge/search",
                     params={"keyword": keyword}, timeout=30)
    resp.raise_for_status()
    results = resp.json()

    if tool_context:
        tool_context.state["last_search"] = {
            "type": "articles", "keyword": keyword, "count": len(results),
        }
        tool_context.state["last_action"] = (
            f"Searched articles for '{keyword}': {len(results)} results"
        )

    return results


def get_articles_by_category(
    category: str, tool_context: ToolContext | None = None,
) -> list[dict]:
    """Get all articles in a specific category."""
    resp = httpx.get(f"{API_BASE}/api/knowledge/category/{category}", timeout=30)
    resp.raise_for_status()
    return resp.json()
