"""
Shape definitions for everything that flows through the graph.

State is what LangGraph actually passes between nodes. WorkflowEvent and
WorkflowResult aren't used by the graph itself — they describe the shape
run_workflow() returns to its callers (CLI, FastAPI) — but they're kept
here alongside State since all three describe "what does the data look
like at each stage," rather than splitting closely-related shapes across
files.
"""

from typing import TypedDict


# Every agent will return some output and to save this output we need state memory (State memory in LangGraph)
class State(TypedDict):
    topic: str
    draft: str
    decision: str
    feedback: str
    revision_count: int


class WorkflowEvent(TypedDict):
    agent: str
    draft: str
    decision: str
    feedback: str
    revision_count: int


class WorkflowResult(TypedDict):
    topic: str
    events: list[WorkflowEvent]
    final_answer: str
    final_decision: str
    revision_count: int
    provider: str
    model: str
