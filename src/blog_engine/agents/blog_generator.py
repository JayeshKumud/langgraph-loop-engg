from typing import TypedDict, Any, Literal

from langchain_groq import ChatGroq
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from pydantic import BaseModel, Field

from blog_engine.config import settings


class Review(BaseModel):
    decision: Literal["PASS", "REVISE"] = Field(
        description="PASS only if the answer satisfies every review rule; otherwise REVISE."
    )
    feedback: str = Field(
        description="Short, specific feedback. Empty string when decision is PASS."
    )


model = ChatGroq(model=settings.llm_gen_model_groq,
                 temperature=settings.temperature,
                 max_tokens=settings.max_tokens,
                 reasoning_effort="none",
                 reasoning_format="hidden")

model_rev = model.with_structured_output(Review)


# Every agent will return some output and to save this output we need state memory (State memory in LangGraph)
class State(TypedDict):
    topic: str
    draft: str
    decision: str
    feedback: str
    revision_count: int


def writer(state: State) -> State | dict[str, str | list[str | dict[Any, Any]] | int]:
    _response = model.invoke(
        [
            {
                "role": "system",
                "content": ("You are the beginner friendly teacher, explain the topic in 50 to 100 words\n"
                            "use simple language, everyday analogies and one tiny example")
            },
            {
                "role": "user",
                "content": f"Explain : {state['topic']}",
            },
        ]
    )
    return {
        "draft": _response.content,
        "decision": "",
        "feedback": "",
        "revision_count": 0,
    }


def reviewer(state: State) -> dict[str, str]:
    # model_rev.invoke() returns a Review Pydantic instance (from
    # with_structured_output), not a dict — access fields as attributes,
    # not via subscripting. The isinstance check below both narrows the
    # type for static analysis (silencing the "Dict | BaseModel" warning)
    # and guards against the model failing to produce valid structured
    # output at runtime, which with_structured_output's typing alone
    # doesn't protect against.
    _response = model_rev.invoke(
        [
            {
                "role": "system",
                "content": ("You are a strict reviewer. Check the answer using ONLY these rules:\n"
                            "1. It is easy for a beginner.\n"
                            "2. It contains an everyday analogy.\n"
                            "3. It contains a tiny concrete example.\n"
                            "4. It stays focused on the requested topic.\n"
                            "If any rule fails, choose REVISE and give one or two precise improvements.")
            },
            {
                "role": "user",
                "content": f"Topic : {state['topic']} \n\n Answer : {state['draft']}",
            }
        ]
    )
    if not isinstance(_response, Review):
        raise TypeError(f"Expected Review from structured output, got {type(_response).__name__}")

    return {
        "decision": _response.decision,
        "feedback": _response.feedback
    }


def reviser(state: State):
    _response = model.invoke(
        [
            {
                "role": "system",
                "content": "You are a strict reviser. Improve the answer using reviewer feedback.\n"
                           "Keep it beginner friendly and concise. Return only the improved answer."
            },
            {
                "role": "user",
                "content": f"Topic : {state['topic']} \n\n "
                           f"Answer : {state['draft']} \n\n "
                           f"feedback : {state['feedback']}"
            },
        ]
    )
    return {
        "draft": _response.content,
        "revision_count": state["revision_count"] + 1
    }


def route_after_review(state: State):
    if state["decision"] == "PASS":
        return "done"
    elif state["revision_count"] >= settings.max_revisions:
        return "done"
    else:
        return "revise"


def define_graph():
    # ---------------------------------------------------------
    # Step 1: Create a StateGraph
    # ---------------------------------------------------------
    # StateGraph is the graph builder.
    #
    # `State` defines the structure of the data/state that
    # will be passed between the nodes.
    #
    # At this point, we are only creating the graph structure.
    builder = StateGraph(State)

    # ---------------------------------------------------------
    # Step 2: Add the "writer" node
    # ---------------------------------------------------------
    # Node name: "writer"
    # Function executed: writer
    #
    # Whenever the graph reaches the "writer" node,
    # the `writer()` function will be executed.
    builder.add_node("writer", writer)

    # ---------------------------------------------------------
    # Step 3: Add the "reviewer" node
    # ---------------------------------------------------------
    # Node name: "reviewer"
    # Function executed: reviewer
    #
    # The reviewer receives the current state and checks
    # the output produced by the writer.
    builder.add_node("reviewer", reviewer)

    # ---------------------------------------------------------
    # Step 4: Add the "reviser" node
    # ---------------------------------------------------------
    # Node name: "reviser"
    # Function executed: reviser
    #
    # This node is used when the reviewer decides that
    # the writer's output needs improvement.
    builder.add_node("reviser", reviser)

    # ---------------------------------------------------------
    # Step 5: Define the starting point
    # ---------------------------------------------------------
    # START is a special LangGraph constant.
    #
    # This means:
    #
    #       START → writer
    #
    # So whenever the graph starts executing, it first
    # calls the writer node.
    builder.add_edge(START, "writer")

    # ---------------------------------------------------------
    # Step 6: Connect writer → reviewer
    # ---------------------------------------------------------
    # After the writer finishes, execution moves to
    # the reviewer node.
    #
    # Flow:
    #
    #       writer → reviewer
    #
    builder.add_edge("writer", "reviewer")

    # ---------------------------------------------------------
    # Step 7: Add conditional routing after reviewer
    # ---------------------------------------------------------
    # The reviewer does not always go to the same node.
    #
    # `route_after_review` is a routing function.
    #
    # It examines the current state/result and returns
    # either:
    #
    #       "revise"
    #
    # or
    #
    #       "done"
    #
    # The dictionary tells LangGraph where each result
    # should go.
    builder.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "revise": "reviser",
            "done": END,
        },
    )

    # ---------------------------------------------------------
    # Step 8: Connect reviser → reviewer
    # ---------------------------------------------------------
    # If the reviewer returns "revise", execution goes:
    #
    #       reviewer → reviser
    #
    # After the reviser improves the content, we send it
    # back to the reviewer for another check.
    #
    # This creates a loop:
    #
    #       reviewer
    #          ↓
    #       reviser
    #          ↓
    #       reviewer
    #
    builder.add_edge("reviser", "reviewer")

    # ---------------------------------------------------------
    # Step 9: Compile the graph
    # ---------------------------------------------------------
    # `builder` contains the graph definition.
    #
    # `compile()` converts that definition into an executable
    # LangGraph application.
    #
    # After this, we can invoke the graph.
    graph = builder.compile()

    # ---------------------------------------------------------
    # Step 10: Return the compiled graph
    # ---------------------------------------------------------
    # Return the executable graph to the caller.
    return graph


def run_workflow():
    initial_state: State = {
        "topic": "Generative AI",
        "draft": "",
        "decision": "",
        "feedback": "",
        "revision_count": 0,
    }


if __name__ == "__main__":
    _state: State = {
        "topic": "Generative AI",
        "draft": "",
        "decision": "",
        "feedback": "",
        "revision_count": 0,
    }

    response = writer(_state)
    print(response)
