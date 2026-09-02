from blog_engine.graph.state import State
from blog_engine.services.llm import llm_service


def reviser(state: State):
    _response = llm_service.model.invoke(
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
