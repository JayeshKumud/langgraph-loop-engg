"""
Routing logic for the graph's conditional edges.
"""
from blog_engine.config import settings
from blog_engine.graph.state import State


def route_after_review(state: State):
    """The loop controller."""
    if state["decision"] == "PASS" or state["revision_count"] >= settings.MAX_REVISIONS:
        return "done"
    return "revise"
