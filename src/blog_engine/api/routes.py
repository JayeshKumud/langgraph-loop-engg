"""
The two HTTP endpoints the GUI needs: the page itself, and the API call
app.js makes when you click "Run Agent Loop".
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel

from blog_engine.api.templating import templates
from blog_engine.graph.state import WorkflowResult
from blog_engine.graph.workflow import run_workflow

router = APIRouter()


class RunRequest(BaseModel):
    topic: str


@router.get("/")
def index(request: Request):
    """Serve the single-page GUI (templates/index.html)."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"example_topic": "What is an AI agent?"},
    )


@router.post("/api/run")
def run(payload: RunRequest) -> WorkflowResult:
    """Called by app.js: runs the writer/reviewer/reviser loop for one topic."""
    return run_workflow(payload.topic)
