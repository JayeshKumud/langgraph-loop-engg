# Workflow

How the writer → reviewer → reviser loop actually works, end to end.

## The three agents

| Agent | File | Job |
|---|---|---|
| Writer | `src/blog_engine/agents/writer.py` | Writes a first draft explaining the topic in 50-100 words, beginner-friendly, with an analogy and a tiny example. |
| Reviewer | `src/blog_engine/agents/reviewer.py` | Checks the current draft against four fixed rules and returns a `PASS`/`REVISE` decision plus feedback. Uses structured output (`Review` schema) instead of free text, so `decision`/`feedback` are always well-formed. |
| Reviser | `src/blog_engine/agents/reviser.py` | Rewrites the draft using the reviewer's feedback, and increments `revision_count`. |

## The review rules

The reviewer checks ONLY these four rules (see the system prompt in
`reviewer.py`):

1. It is easy for a beginner.
2. It contains an everyday analogy.
3. It contains a tiny concrete example.
4. It stays focused on the requested topic.

If any rule fails, the reviewer returns `REVISE` with one or two specific
improvements; otherwise `PASS`.

## The loop itself

```
START → writer → reviewer ─┬─(PASS, or revision_count ≥ MAX_REVISIONS)─→ END
                            └─(REVISE)──────────────────────→ reviser → reviewer (loop)
```

`route_after_review()` (`src/blog_engine/graph/edges.py`) is the loop
controller: it returns `"done"` once the reviewer passes the draft **or**
`MAX_REVISIONS` is reached (default 2, set via the `MAX_REVISIONS` env
var / `Settings.max_revisions`), and `"revise"` otherwise. This guarantees
the loop always terminates even if the reviewer never passes a draft.

The graph itself is assembled once, at import time, in
`src/blog_engine/graph/workflow.py`:

```python
builder = StateGraph(State)
builder.add_node("writer", writer)
builder.add_node("reviewer", reviewer)
builder.add_node("reviser", reviser)

builder.add_edge(START, "writer")
builder.add_edge("writer", "reviewer")
builder.add_conditional_edges("reviewer", route_after_review, {"revise": "reviser", "done": END})
builder.add_edge("reviser", "reviewer")

graph = builder.compile()
```

## State that flows through the graph

Defined in `src/blog_engine/graph/state.py`:

```python
class State(TypedDict):
    topic: str
    draft: str
    decision: str
    feedback: str
    revision_count: int
```

Each node function receives the current `State` and returns only the
fields it changed — LangGraph merges that partial dict back into the
running state before calling the next node.

## Running it: `run_workflow()`

`run_workflow(topic)` (`src/blog_engine/graph/workflow.py`) is the single
entry point both the CLI and the GUI call. It:

1. Builds the initial `State` for the given topic.
2. Streams the graph with `stream_mode="updates"`, so it gets each node's
   output as it happens (not just the final result).
3. Records every node's output as a `WorkflowEvent` — this is what powers
   the GUI's step-by-step timeline (writer → reviewer → reviser → ...).
4. Returns a `WorkflowResult`: the topic, the full list of events, the
   final accepted answer, the final decision, how many revisions were
   used, and which provider/model produced it.

```python
class WorkflowResult(TypedDict):
    topic: str
    events: list[WorkflowEvent]
    final_answer: str
    final_decision: str
    revision_count: int
    provider: str
    model: str
```

Both consumers use this same shape:

- **CLI** (`cli/generate.py`): loops over `result["events"]` and prints
  each agent's output to the terminal.
- **GUI** (`api/routes.py`): `POST /api/run` returns `WorkflowResult`
  directly as JSON; `app.js` renders `events` as the timeline you see in
  the browser.

## Configuration

All tunable values live in `src/blog_engine/config.py`, read from
environment variables (`.env`):

| Setting | Env var | Default |
|---|---|---|
| Generation model | `LLM_GEN_MODEL_GROQ` | `qwen/qwen3.6-27b` |
| Max tokens | `MAX_TOKENS` | `200` |
| Temperature | `TEMPERATURE` | `0.2` |
| Max revisions | `MAX_REVISIONS` | `2` |

**Note:** `LLM_REVIEW_MODEL` / `settings.llm_review_model_groq` is defined
in `config.py` but not currently used anywhere — the reviewer agent
reuses the same `llm_service.model` as the writer and reviser (just
wrapped with `.with_structured_output(Review)`), rather than calling a
separate, cheaper model. Wiring a dedicated review model in would mean
adding a second `ChatGroq` instance to `services/llm.py`.
