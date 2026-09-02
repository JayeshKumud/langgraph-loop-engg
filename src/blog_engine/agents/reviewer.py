from blog_engine.graph.state import State
from blog_engine.models.schemas import Review
from blog_engine.services.llm import llm_service


def reviewer(state: State) -> dict[str, str]:
    # model_rev.invoke() returns a Review Pydantic instance (from
    # with_structured_output), not a dict — access fields as attributes,
    # not via subscripting. The isinstance check below both narrows the
    # type for static analysis (silencing the "Dict | BaseModel" warning)
    # and guards against the model failing to produce valid structured
    # output at runtime, which with_structured_output's typing alone
    # doesn't protect against.
    _response = llm_service.reviewer_model.invoke(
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
