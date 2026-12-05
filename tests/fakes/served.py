"""A board server that runs, as a command reads it with no connect: its `serve.json` in Lem's home
folder and the workspace on the machine's list, so that the line of a question whose one place
is the owner's Inbox holds the board's address of the task's thread
(`board/thread_address.py`)."""

import os
from typing import TYPE_CHECKING

from fakes.records import MOMENT
from lem.board import install, serve_file, workspaces
from lem.board.facts import Facts
from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path

PORT = 4537
HOST = "studio"
URL = f"http://127.0.0.1:{PORT}/"


def served(checkout: Path) -> str:
    """Write the facts of a server that runs and put `checkout` on the list; the board's
    address of the workspace, `URL/HOST/NAME`."""
    home = paths.home(os.environ)
    facts = Facts(
        pid=os.getpid(),
        port=PORT,
        url=URL,
        host=HOST,
        install=install.install_of(),
        home=str(home),
        started=MOMENT,
    )
    serve_file.write(home, facts)
    workspaces.noted(home, checkout)
    named = dict(workspaces.named(workspaces.listed(home), HOST))
    name = next(name for name, path in named.items() if path == str(checkout.resolve()))
    return f"{URL}{HOST}/{name}"
