"""
Shared Jinja2Templates instance and static-files path, kept in their own
module (rather than inside app.py) so both app.py (which mounts the
static directory) and routes.py (which renders templates) can import
from here without either importing the other — avoids a circular import
between "the app that includes the router" and "the router that needs
the app's templates".
"""
from pathlib import Path

from fastapi.templating import Jinja2Templates

PACKAGE_DIR = Path(__file__).resolve().parent.parent  # .../src/blog_engine
STATIC_DIR = PACKAGE_DIR / "static"
TEMPLATES_DIR = PACKAGE_DIR / "templates"

templates = Jinja2Templates(directory=TEMPLATES_DIR)
