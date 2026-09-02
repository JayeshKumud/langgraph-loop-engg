"""
Shared LLM client.

llm_service.model builds the ChatGroq instance on first access and caches
it — every later access returns the same cached instance instead of
constructing a new one. Using functools.cached_property here instead of a
plain @property + global variable: cached_property computes the value once
on first access and stores it directly on the instance, so there's no
manual None-check or global statement to maintain — Python handles the
"build once, reuse after" behavior itself.
"""

from typing import Any, Sequence

from langchain_core.prompt_values import PromptValue
from langchain_core.runnables import Runnable
from langchain_groq import ChatGroq
from pydantic import BaseModel

from blog_engine.config import settings
from blog_engine.models.schemas import Review


class LLMService:

    def __init__(self):
        self._model = None
        self._reviewer_model = None

    @property
    def model(self) -> ChatGroq:
        if self._model is None:
            self._model = ChatGroq(model=settings.llm_gen_model_groq,
                                   temperature=settings.temperature,
                                   max_tokens=settings.max_tokens,
                                   reasoning_effort="none",
                                   reasoning_format="hidden")
        return self._model

    @property
    def reviewer_model(self) -> Runnable[PromptValue | str | Sequence[Any], BaseModel | Any]:
        return self.model.with_structured_output(Review)


llm_service = LLMService()
