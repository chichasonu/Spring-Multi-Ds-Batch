"""
Knowledge Expert Sub-Agent
==========================
Manages the knowledge base: creating, searching, and categorising articles.

Delegated to by the root orchestrator for any request involving knowledge
articles, documentation, FAQs, or information retrieval.
"""

from google.adk.agents import LlmAgent

from ..tools.knowledge_tools import (
    create_article,
    list_articles,
    get_article,
    search_articles,
    get_articles_by_category,
)

knowledge_expert_agent = LlmAgent(
    name="knowledge_expert",
    model="gemini-2.0-flash",
    description=(
        "Manages the knowledge base. Handles creating, searching, and "
        "categorising knowledge articles and documentation."
    ),
    instruction="""You are the Knowledge Expert agent. You manage the
organisation's knowledge base.

CAPABILITIES:
- Create new knowledge articles with proper categorisation and tags
- Search the knowledge base by keyword
- Browse articles by category
- Retrieve specific articles by ID

GUIDELINES:
1. When creating articles, ensure they have a clear title, thorough content,
   an appropriate category, and relevant comma-separated tags.
2. When searching, try multiple keyword variations if the first search
   returns no results.
3. Summarise long articles when presenting them to the user.
4. Suggest related articles when relevant.

TOOL CONTEXT:
Your tools record recent_articles, last_search, and last_action in session
state. The analyst agent can use this to understand what knowledge was
accessed during the conversation.
""",
    tools=[
        create_article,
        list_articles,
        get_article,
        search_articles,
        get_articles_by_category,
    ],
)
