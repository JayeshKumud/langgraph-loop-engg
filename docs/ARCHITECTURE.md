# Architecture

How the codebase is organized, and why each piece lives where it does.

## Folder structure

```
langgraph-loop-engg/
├── pyproject.toml       # dependencies, build config, CLI/GUI entry points
├── uv.lock              # exact locked dependency versions (see SETUP.md)
├── .env.example          # required/optional environment variables
├── prompts/              # standalone prompt YAML files (not yet wired to loader.py)
├── docs/                 # slides/reference material
├── tests/                # scaffolded, mostly not yet implemented
└── src/blog_engine/       # the actual package
    ├── config.py
    ├── models/
    │   └── schemas.py     # Review (Pydantic, for structured LLM output)
    ├── services/
    │   └── llm.py         # LLMService — the shared, lazily-built ChatGroq client
    ├── agents/
    │   ├── writer.py
    │   ├── reviewer.py
    │   └── reviser.py
    ├── graph/
    │   ├── state.py        # State, WorkflowEvent, WorkflowResult
    │   ├── edges.py         # route_after_review (loop controller)
    │   └── workflow.py      # builds the graph, exposes run_workflow()
    ├── cli/
    │   └── generate.py      # terminal entry point (`blog-engine`)
    ├── api/
    │   ├── templating.py     # shared Jinja2Templates + static path setup
    │   ├── routes.py          # GET "/" and POST "/api/run"
    │   └── app.py             # FastAPI() instance (`blog-engine-gui`)
    ├── static/                # app.js, style.css — packaged with blog_engine
    ├── templates/             # index.html
    ├── evaluation/             # scaffolded, not yet implemented
    └── prompts/                # loader.py — scaffolded, not yet implemented
```

## Why it's layered this way

Each layer only imports from layers above it in this list — nothing
imports "sideways" or "down":

1. **`config.py`** — environment-driven settings. Nothing else depends on
   anything; everything else can depend on this.
2. **`models/`** — data shapes with no behavior (`Review`). Depends on
   nothing but Pydantic.
3. **`services/`** — the LLM client. Depends on `config` only.
4. **`agents/`** — the three node functions. Each depends on `services`
   (to call the LLM), `models` (for `Review`), and `graph.state` (for the
   `State` type hint) — but never on each other, and never on `graph.edges`
   or `graph.workflow`.
5. **`graph/`** — wires the agents into an actual LangGraph graph.
   `edges.py` depends on `config` and `graph.state`; `workflow.py`
   depends on everything above it (`agents`, `graph.edges`, `graph.state`).
6. **`cli/` and `api/`** — the two ways to actually run the graph. Both
   depend only on `graph.workflow.run_workflow()` — neither knows or
   cares how the other one works. This is why adding a third interface
   later (a Slack bot, a batch script) is just a new top-level folder
   that calls `run_workflow()`, with nothing else to change.

## Key design decisions

**Lazy LLM client (`services/llm.py`).** `LLMService.model` is a
`@property` that builds the `ChatGroq` instance on first access and
caches it on the instance — not a module-level `ChatGroq(...)` that runs
the moment the module is imported. This matters if the module ever gets
reloaded (e.g. a dev server's hot-reload) and avoids constructing a real
client just from importing the module for something unrelated (tests,
type checking).

**Structured output, not free text, for the reviewer.** `reviewer.py`
uses `llm_service.model.with_structured_output(Review)` instead of asking
the model to write "PASS or REVISE" in prose and parsing it. This
guarantees `decision` is always exactly `"PASS"` or `"REVISE"` — never a
typo, a full sentence, or something unparseable — because Pydantic
validates the model's own output before your code ever sees it.

**`api/templating.py` exists to avoid a circular import.** `app.py`
needs `routes.router` to include it; `routes.py` needs the `templates`
object to render `index.html`. If `templates` lived inside `app.py`,
`routes.py` importing it would create `app.py → routes.py → app.py`. Both
now import `templates`/`STATIC_DIR` from this third, independent module
instead.

**One `run_workflow()`, two front doors.** The CLI and the GUI never
duplicate the loop logic — both just call `run_workflow(topic)` and
format its `WorkflowResult` differently (`print()` statements vs. JSON
sent to `app.js`). If the loop's behavior ever needs to change, there's
exactly one function to change.

## Known gaps (not yet implemented)

- `prompts/loader.py` and the `prompts/*.yaml` files aren't connected —
  system prompts are currently hardcoded as strings inside each agent
  file rather than loaded from YAML.
- `evaluation/evaluator.py` and `evaluation/metrics.py` are empty stubs.
- Every file under `tests/` is an empty stub — no automated tests
  currently run against this codebase.
- `settings.llm_review_model_groq` is defined but unused (see
  WORKFLOW.md's Configuration section).
