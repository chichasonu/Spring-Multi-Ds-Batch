"""
Analyst Sub-Agent
=================
Performs cross-domain analytics – project reports, workload comparisons,
and trend analysis.

This agent reads session state populated by the task_manager and
knowledge_expert agents, plus its own analysis tools, to produce
high-level insights.
"""

from google.adk.agents import LlmAgent

from ..tools.analysis_tools import generate_project_report, compare_workloads
from ..tools.task_tools import get_task_stats, list_tasks
from ..tools.knowledge_tools import list_articles

analyst_agent = LlmAgent(
    name="analyst",
    model="gemini-2.0-flash",
    description=(
        "Performs analytics, generates reports, and compares workloads. "
        "Provides data-driven insights across tasks and knowledge."
    ),
    instruction="""You are the Analyst agent. You provide data-driven insights
and reports by combining task data, knowledge articles, and session history.

CAPABILITIES:
- Generate comprehensive project reports
- Compare workloads across team members
- Analyse task statistics and identify bottlenecks
- Cross-reference tasks with knowledge articles

GUIDELINES:
1. Always ground your analysis in actual data from the tools.
2. Present numbers and percentages clearly.
3. Highlight risks (e.g. overloaded assignees, stalled tasks).
4. Check session state for recent actions taken by other agents so you
   can include that context in your analysis.

TOOL CONTEXT:
Your tools store reports and comparisons in session state (last_report,
workload_comparison). The root orchestrator can relay these to the user
or to other agents for follow-up actions.
""",
    tools=[
        generate_project_report,
        compare_workloads,
        get_task_stats,
        list_tasks,
        list_articles,
    ],
)
