# langgraph-loop-engg

A small self-correcting multi-agent system built with **LangGraph** and
**Groq**: a **Writer** drafts a beginner-friendly explanation of a topic,
a **Reviewer** checks it against a fixed rubric, and — if it fails — a
**Reviser** improves it and sends it back to the Reviewer. The loop
repeats until the Reviewer passes the draft or a revision limit is hit.

It's available two ways: a terminal demo, and a small web GUI.

## Quick start

See **[SETUP.md](SETUP.md)** for full environment setup. Short version:

```powershell
uv sync
copy .env.example .env   # then fill in GROQ_API_KEY
uv run blog-engine-gui   # opens at http://localhost:8000
```

## What's in this repo

| Doc | Covers |
|---|---|
| [SETUP.md](SETUP.md) | Installing uv, dependencies, environment variables |
| [WORKFLOW.md](WORKFLOW.md) | How the writer/reviewer/reviser loop actually works |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Folder structure and why each piece lives where it does |

## Running it

```powershell
# CLI — prompts for a topic, prints the full trace to the terminal
uv run blog-engine

# GUI — FastAPI + a small HTML/CSS/JS frontend
uv run blog-engine-gui
```

## Project status

Core loop (writer → reviewer → reviser), CLI, and GUI are working.
`src/blog_engine/prompts/loader.py`, `evaluation/`, and the test suite
under `tests/` are scaffolded but not yet implemented.
