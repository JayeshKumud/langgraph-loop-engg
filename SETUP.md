# Setup

This project uses [uv](https://docs.astral.sh/uv/) to manage the Python
version, virtual environment, and dependencies together.

## What uv does here

`uv` replaces three things you'd normally handle separately: installing
the right Python version, creating/activating a virtual environment, and
installing packages with `pip`. It reads `pyproject.toml` and does all
three in one command (`uv sync`).

## What `uv.lock` is

`pyproject.toml` lists dependencies without exact versions (e.g.
`"langgraph"`, not `"langgraph==0.2.3"`). The first time you run
`uv sync`, uv resolves every dependency down to one exact version and
writes the result into `uv.lock`. Every `uv sync` after that installs
exactly what's in the lock file, so you, a teammate, and CI all get the
identical environment — until someone runs `uv add`/`uv remove`, which
updates the lock file to match. **Commit `uv.lock` to git.**

---

## First-time setup

```powershell
# 1. Go to the project
cd D:\Projects\langgraph-loop-engg

# 2. Install uv (skip if already installed — check with: uv --version)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 3. Install the exact Python version this project needs
uv python install 3.12

# 4. Create the venv, resolve dependencies, install the project
uv sync

# 5. Copy the environment template and fill in your key
copy .env.example .env
```

Open `.env` and set:

```
GROQ_API_KEY=<your_key>
```

That's the only key the app currently reads (`ChatGroq` picks it up from
the environment automatically). `HUGGINGFACEHUB_API_TOKEN`, `HF_TOKEN`,
and `GEMINI_API_KEY` are placeholders in `.env.example` for providers
that aren't wired into the code yet — safe to leave blank for now.

## Verify the install

```powershell
uv run python -c "import langgraph; print('LangGraph:', langgraph.__version__)"
uv run python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
```

## Running the project

```powershell
# CLI: prompts for a topic, prints the writer/reviewer/reviser trace
uv run blog-engine

# GUI: starts the FastAPI app at http://localhost:8000
uv run blog-engine-gui
```

See `README.md` for a fuller description of both, and `WORKFLOW.md` /
`ARCHITECTURE.md` for how the project is put together internally.

## Day-to-day commands

```powershell
uv add <package>       # install a new dependency, update pyproject.toml + uv.lock
uv remove <package>    # remove a dependency
uv sync                # re-sync after pulling changes that touched pyproject.toml/uv.lock
uv run pytest          # run the test suite
```
