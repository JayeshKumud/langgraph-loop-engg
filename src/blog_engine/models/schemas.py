"""
Pydantic schemas used for structured LLM output.
"""
from typing import Literal

from pydantic import BaseModel, Field


class Review(BaseModel):
    decision: Literal["PASS", "REVISE"] = Field(
        description="PASS only if the answer satisfies every review rule; otherwise REVISE."
    )
    feedback: str = Field(
        description="Short, specific feedback. Empty string when decision is PASS."
    )
