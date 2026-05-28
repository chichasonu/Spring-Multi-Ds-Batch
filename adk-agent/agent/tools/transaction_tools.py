"""
Transaction tools with multi-turn conversation support.

These tools use ToolContext extensively to maintain conversation state
so that follow-up questions can reference previous results without
the user repeating context. For example:

  Turn 1: "Show my transactions"       → stores all txns in state
  Turn 2: "Show details for May 15th"  → filters from stored context
  Turn 3: "What's my total credit this month?" → uses date context

Key session state keys used:
  - last_transactions: the most recently fetched list of transactions
  - last_transaction_query: metadata about the last query (type, filters)
  - transaction_date_context: date/range the user is currently exploring
  - transaction_summary: most recent credit/debit summary
  - conversation_turn_count: tracks how many transaction-related turns
"""

import json
import httpx
from google.adk.tools import ToolContext

API_BASE = "http://localhost:8080"


def list_all_transactions(tool_context: ToolContext | None = None) -> list[dict]:
    """List all transactions. Results are stored in session state for follow-up queries.

    After calling this, the user can ask follow-up questions like:
    - "Show transactions on May 15th"
    - "How much did I spend on groceries?"
    - "What's my total credit?"
    """
    resp = httpx.get(f"{API_BASE}/api/transactions", timeout=30)
    resp.raise_for_status()
    transactions = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_transactions"] = transactions
        state["last_transaction_query"] = {
            "type": "list_all", "count": len(transactions),
        }
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = f"Listed {len(transactions)} transactions"

    return transactions


def get_transactions_by_date(
    date: str,
    tool_context: ToolContext | None = None,
) -> list[dict]:
    """Get all transactions on a specific date (yyyy-MM-dd).

    Stores the date in session state so subsequent questions like
    "show me the details" or "total for that day" use the same date.

    Args:
        date: Date in yyyy-MM-dd format.
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/date/{date}", timeout=30)
    resp.raise_for_status()
    transactions = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_transactions"] = transactions
        state["transaction_date_context"] = {"type": "single_date", "date": date}
        state["last_transaction_query"] = {
            "type": "by_date", "date": date, "count": len(transactions),
        }
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = f"Found {len(transactions)} transactions on {date}"

    return transactions


def get_transactions_by_date_range(
    start_date: str,
    end_date: str,
    tool_context: ToolContext | None = None,
) -> list[dict]:
    """Get transactions within a date range.

    Args:
        start_date: Start date (yyyy-MM-dd).
        end_date: End date (yyyy-MM-dd).
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/range",
                     params={"startDate": start_date, "endDate": end_date}, timeout=30)
    resp.raise_for_status()
    transactions = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_transactions"] = transactions
        state["transaction_date_context"] = {
            "type": "range", "start": start_date, "end": end_date,
        }
        state["last_transaction_query"] = {
            "type": "by_range", "start": start_date, "end": end_date,
            "count": len(transactions),
        }
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = (
            f"Found {len(transactions)} transactions from {start_date} to {end_date}"
        )

    return transactions


def get_transaction_detail(
    transaction_id: int,
    tool_context: ToolContext | None = None,
) -> dict:
    """Get full details of a single transaction by ID.

    Args:
        transaction_id: The transaction ID.
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/{transaction_id}", timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_viewed_transaction"] = result
        state["last_action"] = f"Viewed transaction {transaction_id} detail"
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1

    return result


def get_transactions_by_type(
    transaction_type: str,
    tool_context: ToolContext | None = None,
) -> list[dict]:
    """Get all CREDIT or DEBIT transactions.

    Args:
        transaction_type: Either "CREDIT" or "DEBIT".
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/type/{transaction_type.upper()}", timeout=30)
    resp.raise_for_status()
    transactions = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_transactions"] = transactions
        state["last_transaction_query"] = {
            "type": "by_type", "transaction_type": transaction_type.upper(),
            "count": len(transactions),
        }
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = f"Found {len(transactions)} {transaction_type.upper()} transactions"

    return transactions


def search_transactions(
    keyword: str,
    tool_context: ToolContext | None = None,
) -> list[dict]:
    """Search transactions by keyword in description or counterparty.

    Args:
        keyword: Search term.
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/search",
                     params={"keyword": keyword}, timeout=30)
    resp.raise_for_status()
    results = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_transactions"] = results
        state["last_transaction_query"] = {
            "type": "search", "keyword": keyword, "count": len(results),
        }
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = f"Searched transactions for '{keyword}': {len(results)} results"

    return results


def get_credit_debit_summary(
    start_date: str,
    end_date: str,
    tool_context: ToolContext | None = None,
) -> dict:
    """Get total credit and debit amounts for a date range, with category breakdown.

    This is the primary tool for questions like:
    - "What's my total credit/debit this month?"
    - "How much did I spend in May 2025?"
    - "Show me a summary for last year"

    Args:
        start_date: Start date (yyyy-MM-dd).
        end_date: End date (yyyy-MM-dd).
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/summary",
                     params={"startDate": start_date, "endDate": end_date}, timeout=30)
    resp.raise_for_status()
    summary = resp.json()

    if tool_context:
        state = tool_context.state
        state["transaction_summary"] = summary
        state["transaction_date_context"] = {
            "type": "range", "start": start_date, "end": end_date,
        }
        state["last_transaction_query"] = {
            "type": "summary", "start": start_date, "end": end_date,
        }
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = (
            f"Generated credit/debit summary for {start_date} to {end_date}"
        )

    return summary


def get_monthly_transaction_summary(
    year: int,
    month: int,
    tool_context: ToolContext | None = None,
) -> dict:
    """Get total credit/debit summary for a specific month.

    Args:
        year: Year (e.g. 2025).
        month: Month number (1-12).
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/summary/monthly/{year}/{month}", timeout=30)
    resp.raise_for_status()
    summary = resp.json()

    if tool_context:
        state = tool_context.state
        state["transaction_summary"] = summary
        state["transaction_date_context"] = {
            "type": "month", "year": year, "month": month,
        }
        state["last_transaction_query"] = {
            "type": "monthly_summary", "year": year, "month": month,
        }
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = f"Generated monthly summary for {year}-{month:02d}"

    return summary


def get_yearly_transaction_summary(
    year: int,
    tool_context: ToolContext | None = None,
) -> dict:
    """Get total credit/debit summary for a full year.

    Args:
        year: Year (e.g. 2025).
        tool_context: ADK-injected context.
    """
    resp = httpx.get(f"{API_BASE}/api/transactions/summary/yearly/{year}", timeout=30)
    resp.raise_for_status()
    summary = resp.json()

    if tool_context:
        state = tool_context.state
        state["transaction_summary"] = summary
        state["transaction_date_context"] = {"type": "year", "year": year}
        state["last_transaction_query"] = {"type": "yearly_summary", "year": year}
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1
        state["last_action"] = f"Generated yearly summary for {year}"

    return summary


def create_transaction(
    transaction_type: str,
    amount: float,
    description: str,
    category: str,
    transaction_date: str,
    counterparty: str = "",
    account_id: str = "",
    currency: str = "USD",
    tool_context: ToolContext | None = None,
) -> dict:
    """Create a new transaction.

    Args:
        transaction_type: CREDIT or DEBIT.
        amount: Transaction amount.
        description: What the transaction is for.
        category: Category (e.g. Salary, Groceries, Utilities).
        transaction_date: Date in yyyy-MM-dd format.
        counterparty: The other party.
        account_id: Account identifier.
        currency: Currency code (default USD).
        tool_context: ADK-injected context.
    """
    payload = {
        "type": transaction_type.upper(), "amount": amount,
        "description": description, "category": category,
        "transactionDate": transaction_date, "currency": currency,
    }
    if counterparty:
        payload["counterparty"] = counterparty
    if account_id:
        payload["accountId"] = account_id

    resp = httpx.post(f"{API_BASE}/api/transactions", json=payload, timeout=30)
    resp.raise_for_status()
    result = resp.json()

    if tool_context:
        state = tool_context.state
        state["last_action"] = (
            f"Created {transaction_type.upper()} transaction of {amount} {currency}"
        )
        state["transaction_turn_count"] = state.get("transaction_turn_count", 0) + 1

    return result
