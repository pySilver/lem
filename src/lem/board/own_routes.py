"""The server's own addresses, the last table of the app: who it is and its stop, the workspaces
as data, the board as an app of a home screen, a task's raw page and pictures, the view of a
task's explainer page over the whole board (`explainer_page.py`), the address of a task's thread
in the owner's Inbox (`thread.py`), and last the addresses that go to the page they mean
(`aliases.py`). A GET answers HEAD with its headers alone."""

from starlette.routing import Route

from lem.board import aliases, explainer_page, manifest, own, taskfiles, thread
from lem.board.pages.routes import FALLBACK_ROUTES

TASK = "/{host}/{workspace}/tasks/{slug}"
GET = ("GET",)
POST = ("POST",)

ROUTES = (
    Route("/api/server", own.server, methods=GET),
    Route("/api/server/stop", own.stop, methods=POST),
    Route("/api/workspaces", own.spaces, methods=GET),
    Route("/manifest.webmanifest", manifest.manifest, methods=GET),
    Route(f"{TASK}/raw/{{path:path}}", taskfiles.raw, methods=GET),
    Route(f"{TASK}/media/{{path:path}}", taskfiles.media, methods=GET),
    Route(f"{TASK}/explainer/{{path:path}}", explainer_page.explainer, methods=GET),
    Route("/{host}/{workspace}/inbox/{slug}", thread.thread, methods=GET),
    *FALLBACK_ROUTES,
    *aliases.ROUTES,
)
