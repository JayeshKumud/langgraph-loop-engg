# Setup

This project uses [uv](https://docs.astral.sh/uv/) to manage the Python version, virtual environment, and dependencies
together — replacing the old manual `venv` + `pip` workflow.

## What uv actually does here

`uv` is a single tool that replaces three separate things you'd normally juggle by hand: installing the right Python
version, creating/activating a virtual environment, and installing packages with `pip`. It reads
`pyproject.toml` to know what your project depends on, and does all three in one step (`uv sync`), reliably and fast.

## What `uv.lock` is and why it matters

`pyproject.toml` lists dependencies loosely (e.g. `"langgraph"`, with no version pinned). That's fine for humans reading
it, but it means two people running `pip install .` on different days could get two different sets of actual package
versions — whatever happens to be newest at the time.

`uv.lock` fixes that: the first time you run `uv sync`, uv resolves every dependency (and every dependency of those
dependencies) down to one exact version for each, and writes the whole resolved set into `uv.lock`. From then on,
`uv sync` installs exactly what's in the lock file instead of re-resolving — so you, a teammate, and CI all get
byte-for-byte the same environment, every time, until someone deliberately changes a dependency (via `uv add`/
`uv remove`) and the lock file updates to match.

**Commit `uv.lock` to git.** It's what makes the environment reproducible across machines — treat it like
`package-lock.json` in a Node project.

---

## First-time setup

```powershell
# 1. Go to your project
cd D:\Projects\langgraph-loop-engg

# 2. Install uv (skip if already installed — check with: uv --version)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 3. Let uv install the exact Python version this project needs
#    (reads requires-python from pyproject.toml)
uv python install 3.12

# 4. Create the venv, resolve dependencies, and install the project
#    (reads pyproject.toml, writes/uses uv.lock, creates .venv)
uv sync

# 5. Verify installed packages
uv pip list

# 6. Verify LangGraph
uv run python -c "import langgraph; print('LangGraph:', langgraph.__version__)"

# 7. Verify Pydantic
uv run python -c "import pydantic; print('Pydantic:', pydantic.__version__)"

# 8. Verify LangChain
uv run python -c "import langchain; print('LangChain:', langchain.__version__)"

# 9. Check project status
git status
```

No manual activation step is needed — `uv run <command>` always runs inside the project's `.venv` automatically. If you
want an activated shell instead (e.g. to just type `python` directly), you can still run
`.\.venv\Scripts\Activate.ps1` after `uv sync` — the venv uv creates is a completely normal one.

## Day-to-day commands

```powershell
# Add a new dependency (updates pyproject.toml AND uv.lock together)
uv add streamlit

# Remove a dependency
uv remove streamlit

# Re-sync after pulling changes that touched pyproject.toml/uv.lock
uv sync

# Run anything inside the project's environment
uv run python -m blog_engine.agents.blog_generator
uv run pytest
```