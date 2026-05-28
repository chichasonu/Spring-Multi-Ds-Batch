"""HTTP client for the Spring Boot Knowledge & Task Management API."""

import httpx
from typing import Any

DEFAULT_BASE_URL = "http://localhost:8080"


class ApiClient:
    """Wraps all REST calls to the Spring Boot API."""

    def __init__(self, base_url: str = DEFAULT_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(base_url=self.base_url, timeout=30.0)

    def close(self):
        self._client.close()

    # ── Tasks ──────────────────────────────────────────────────────────

    def create_task(self, title: str, description: str = "",
                    priority: str = "MEDIUM", assignee: str = "",
                    project_id: int | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "title": title,
            "description": description,
            "priority": priority,
        }
        if assignee:
            payload["assignee"] = assignee
        if project_id is not None:
            payload["projectId"] = project_id
        resp = self._client.post("/api/tasks", json=payload)
        resp.raise_for_status()
        return resp.json()

    def list_tasks(self) -> list[dict[str, Any]]:
        resp = self._client.get("/api/tasks")
        resp.raise_for_status()
        return resp.json()

    def get_task(self, task_id: int) -> dict[str, Any]:
        resp = self._client.get(f"/api/tasks/{task_id}")
        resp.raise_for_status()
        return resp.json()

    def update_task(self, task_id: int, **fields: Any) -> dict[str, Any]:
        resp = self._client.put(f"/api/tasks/{task_id}", json=fields)
        resp.raise_for_status()
        return resp.json()

    def delete_task(self, task_id: int) -> str:
        resp = self._client.delete(f"/api/tasks/{task_id}")
        resp.raise_for_status()
        return f"Task {task_id} deleted"

    def search_tasks(self, keyword: str) -> list[dict[str, Any]]:
        resp = self._client.get("/api/tasks/search", params={"keyword": keyword})
        resp.raise_for_status()
        return resp.json()

    def get_tasks_by_status(self, status: str) -> list[dict[str, Any]]:
        resp = self._client.get(f"/api/tasks/status/{status.upper()}")
        resp.raise_for_status()
        return resp.json()

    def get_task_stats(self) -> dict[str, Any]:
        resp = self._client.get("/api/tasks/stats")
        resp.raise_for_status()
        return resp.json()

    # ── Projects ───────────────────────────────────────────────────────

    def create_project(self, name: str, description: str = "") -> dict[str, Any]:
        resp = self._client.post("/api/projects",
                                 json={"name": name, "description": description})
        resp.raise_for_status()
        return resp.json()

    def list_projects(self) -> list[dict[str, Any]]:
        resp = self._client.get("/api/projects")
        resp.raise_for_status()
        return resp.json()

    def get_project(self, project_id: int) -> dict[str, Any]:
        resp = self._client.get(f"/api/projects/{project_id}")
        resp.raise_for_status()
        return resp.json()

    # ── Knowledge Articles ─────────────────────────────────────────────

    def create_article(self, title: str, content: str, category: str,
                       tags: str = "", author: str = "") -> dict[str, Any]:
        resp = self._client.post("/api/knowledge", json={
            "title": title, "content": content, "category": category,
            "tags": tags, "author": author,
        })
        resp.raise_for_status()
        return resp.json()

    def list_articles(self) -> list[dict[str, Any]]:
        resp = self._client.get("/api/knowledge")
        resp.raise_for_status()
        return resp.json()

    def get_article(self, article_id: int) -> dict[str, Any]:
        resp = self._client.get(f"/api/knowledge/{article_id}")
        resp.raise_for_status()
        return resp.json()

    def search_articles(self, keyword: str) -> list[dict[str, Any]]:
        resp = self._client.get("/api/knowledge/search",
                                params={"keyword": keyword})
        resp.raise_for_status()
        return resp.json()

    def get_articles_by_category(self, category: str) -> list[dict[str, Any]]:
        resp = self._client.get(f"/api/knowledge/category/{category}")
        resp.raise_for_status()
        return resp.json()

    # ── Transactions ───────────────────────────────────────────────────

    def create_transaction(self, type: str, amount: float, description: str,
                           category: str, transaction_date: str,
                           counterparty: str = "", account_id: str = "",
                           currency: str = "USD") -> dict[str, Any]:
        payload: dict[str, Any] = {
            "type": type, "amount": amount, "description": description,
            "category": category, "transactionDate": transaction_date,
            "currency": currency,
        }
        if counterparty:
            payload["counterparty"] = counterparty
        if account_id:
            payload["accountId"] = account_id
        resp = self._client.post("/api/transactions", json=payload)
        resp.raise_for_status()
        return resp.json()

    def list_transactions(self) -> list[dict[str, Any]]:
        resp = self._client.get("/api/transactions")
        resp.raise_for_status()
        return resp.json()

    def get_transaction(self, transaction_id: int) -> dict[str, Any]:
        resp = self._client.get(f"/api/transactions/{transaction_id}")
        resp.raise_for_status()
        return resp.json()

    def get_transactions_by_date(self, date: str) -> list[dict[str, Any]]:
        resp = self._client.get(f"/api/transactions/date/{date}")
        resp.raise_for_status()
        return resp.json()

    def get_transactions_by_range(self, start_date: str,
                                   end_date: str) -> list[dict[str, Any]]:
        resp = self._client.get("/api/transactions/range",
                                params={"startDate": start_date, "endDate": end_date})
        resp.raise_for_status()
        return resp.json()

    def get_transactions_by_type(self, type: str) -> list[dict[str, Any]]:
        resp = self._client.get(f"/api/transactions/type/{type.upper()}")
        resp.raise_for_status()
        return resp.json()

    def search_transactions(self, keyword: str) -> list[dict[str, Any]]:
        resp = self._client.get("/api/transactions/search",
                                params={"keyword": keyword})
        resp.raise_for_status()
        return resp.json()

    def get_transaction_summary(self, start_date: str,
                                 end_date: str) -> dict[str, Any]:
        resp = self._client.get("/api/transactions/summary",
                                params={"startDate": start_date, "endDate": end_date})
        resp.raise_for_status()
        return resp.json()

    def get_monthly_summary(self, year: int, month: int) -> dict[str, Any]:
        resp = self._client.get(f"/api/transactions/summary/monthly/{year}/{month}")
        resp.raise_for_status()
        return resp.json()

    def get_yearly_summary(self, year: int) -> dict[str, Any]:
        resp = self._client.get(f"/api/transactions/summary/yearly/{year}")
        resp.raise_for_status()
        return resp.json()
