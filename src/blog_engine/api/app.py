"""
The FastAPI application: mounts static files, includes the routes, and
exposes main() as the `blog-engine-gui` script registered in
pyproject.toml.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from blog_engine.api.routes import router
from blog_engine.api.templating import STATIC_DIR

app = FastAPI(title="Self-Correcting Multi-Agent Blog Engine")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(router)


def main() -> None:
    """Entry point registered as the `blog-engine-gui` script."""
    import uvicorn

    uvicorn.run("blog_engine.api.app:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
