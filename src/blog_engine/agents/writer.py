from typing import Any

from blog_engine.graph.state import State
from blog_engine.services.llm import llm_service


def writer(state: State) -> State | dict[str, str | list[str | dict[Any, Any]] | int]:
    _response = llm_service.model.invoke(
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
