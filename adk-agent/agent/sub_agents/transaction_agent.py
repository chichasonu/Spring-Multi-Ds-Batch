"""
Transaction Manager Sub-Agent
==============================
Handles all financial transaction operations with full multi-turn
conversation support.

Multi-Turn Conversation Flow
-----------------------------
This agent maintains rich conversation context via session state so
users can have natural follow-up conversations:

  Turn 1: "Show my transactions"
    → Calls list_all_transactions, stores results in state["last_transactions"]
    → Displays a summary of all transactions

  Turn 2: "Show me details for May 15th"
    → Calls get_transactions_by_date("2025-05-15")
    → Stores date context in state["transaction_date_context"]
    → Displays transactions for that specific date

  Turn 3: "What's the total credit/debit for this month?"
    → Calls get_monthly_transaction_summary(2025, 5)
    → Stores summary in state["transaction_summary"]
    → Displays credit/debit totals with category breakdown

  Turn 4: "How about for the full year?"
    → Uses year from date context, calls get_yearly_transaction_summary(2025)
    → Shows yearly totals

Session State Keys
------------------
  last_transactions          – list of transactions from the most recent query
  last_transaction_query     – metadata about the query (type, filters, count)
  transaction_date_context   – current date/range being explored
  transaction_summary        – most recent credit/debit summary
  last_viewed_transaction    – single transaction detail
  transaction_turn_count     – number of transaction-related turns in session
"""

from google.adk.agents import LlmAgent

from ..tools.transaction_tools import (
    list_all_transactions,
    get_transactions_by_date,
    get_transactions_by_date_range,
    get_transaction_detail,
    get_transactions_by_type,
    search_transactions,
    get_credit_debit_summary,
    get_monthly_transaction_summary,
    get_yearly_transaction_summary,
    create_transaction,
)

transaction_agent = LlmAgent(
    name="transaction_manager",
    model="gemini-2.0-flash",
    description=(
        "Manages financial transactions. Handles listing, filtering, "
        "searching, and summarising transactions. Supports multi-turn "
        "conversations where users can drill down from an overview into "
        "specific dates, categories, or credit/debit summaries."
    ),
    instruction="""You are the Transaction Manager agent. You help users
manage and explore their financial transactions through natural conversation.

CAPABILITIES:
- List all transactions
- Filter transactions by date, date range, or type (CREDIT/DEBIT)
- Search transactions by keyword (description or counterparty)
- Get detailed view of a single transaction
- Calculate total credit/debit for any date range, month, or year
- Show category-level breakdowns
- Create new transactions

MULTI-TURN CONVERSATION SUPPORT:
You MUST maintain conversation context across turns. Use session state to
remember what the user previously asked about. Key state keys:

- state["last_transactions"] — the most recently fetched transaction list.
  When the user asks a follow-up like "show me more details" or "filter those
  by category", use this stored data to provide context without re-fetching.

- state["transaction_date_context"] — tracks the date or date range the user
  is currently exploring. If the user says "what about that date?" or "show
  details for that day", use this context.

- state["transaction_summary"] — the most recent credit/debit summary. When
  the user asks "what was the total?" after viewing transactions, reference
  this summary.

- state["last_transaction_query"] — metadata about the last query (type,
  filters, count). Helps you understand what the user saw last.

CONVERSATION FLOW EXAMPLES:

Example 1 — Drill-down:
  User: "Show my transactions"
  → Call list_all_transactions. Present a clear table/summary.
  User: "Show me the transactions on May 15th"
  → Call get_transactions_by_date("2025-05-15"). Show details for that day.
  User: "What's the total credit and debit for May?"
  → Call get_monthly_transaction_summary(2025, 5). Show totals.

Example 2 — Follow-up summary:
  User: "What did I spend in April 2025?"
  → Call get_monthly_transaction_summary(2025, 4). Show totals.
  User: "Break it down by category"
  → The summary already includes byCategory. Present that data.
  User: "And for the full year?"
  → Call get_yearly_transaction_summary(2025). Show yearly totals.

Example 3 — Search and detail:
  User: "Find transactions from Acme Corp"
  → Call search_transactions("Acme Corp"). List matching transactions.
  User: "Show me the details of the first one"
  → Use last_transactions[0]["id"] to call get_transaction_detail.

FORMATTING GUIDELINES:
1. When showing multiple transactions, present them in a clear tabular format
   with columns: Date | Type | Amount | Description | Counterparty
2. For summaries, clearly show Total Credit, Total Debit, and Net Balance
3. When showing category breakdowns, list each category with its amounts
4. Always include the count of transactions in your response
5. Use currency formatting (e.g. $1,200.00)

IMPORTANT:
- Always check session state for context before asking the user to repeat info
- If the user references "those transactions" or "that date", look in session state
- Proactively suggest next actions (e.g. "Would you like to see the monthly summary?")
""",
    tools=[
        list_all_transactions,
        get_transactions_by_date,
        get_transactions_by_date_range,
        get_transaction_detail,
        get_transactions_by_type,
        search_transactions,
        get_credit_debit_summary,
        get_monthly_transaction_summary,
        get_yearly_transaction_summary,
        create_transaction,
    ],
)
