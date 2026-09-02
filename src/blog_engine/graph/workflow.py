"""
Assembles the graph from nodes.py and edges.py, and exposes run_workflow()
as the single entry point other layers (CLI, FastAPI) call to actually
run it.
"""
from langgraph.graph import END, START, StateGraph

from blog_engine.agents.reviewer import reviewer
from blog_engine.agents.reviser import reviser
from blog_engine.agents.writer import writer
from blog_engine.config import settings
from blog_engine.graph.edges import route_after_review
from blog_engine.graph.state import State, WorkflowEvent, WorkflowResult

builder = StateGraph(State)
builder.add_node("writer", writer)
builder.add_node("reviewer", reviewer)
builder.add_node("reviser", reviser)

builder.add_edge(START, "writer")
builder.add_edge("writer", "reviewer")
builder.add_conditional_edges("reviewer",
                              route_after_review,
                              {"revise": "reviser", "done": END})
builder.add_edge("reviser", "reviewer")

graph = builder.compile()


def run_workflow(topic: str) -> WorkflowResult:
    """Run the graph and return data that both the CLI and FastAPI UI can use."""
    state: State = {
        "topic": topic,
        "draft": "",
        "feedback": "",
        "decision": "",
        "revision_count": 0,
    }

    events: list[WorkflowEvent] = []
    for update in graph.stream(state, stream_mode="updates"):
        for node_name, values in update.items():
            state.update(values)
            events.append(
                {
                    "agent": node_name,
                    "draft": values.get("draft", ""),
                    "decision": values.get("decision", ""),
                    "feedback": values.get("feedback", ""),
                    "revision_count": state["revision_count"],
                }
            )

    return {
        "topic": topic,
        "events": events,
        "final_answer": state["draft"],
        "final_decision": state["decision"],
        "revision_count": state["revision_count"],
        "provider": "Groq",
        "model": settings.llm_gen_model_groq,
    }
