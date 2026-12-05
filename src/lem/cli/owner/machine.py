"""What `lem owner busy` and `lem owner back` read of this machine: its name, as its board names
it, and the repositories its board shows (`board/workspaces.py`)."""

import os
import socket
from pathlib import Path

from lem.board import workspaces
from lem.kernel import paths


def name() -> str:
    """This machine's short host name, as the board names it."""
    return workspaces.word(socket.gethostname().split(".")[0]) or "this-mac"


def checkouts() -> tuple[Path, ...]:
    """The main checkouts the machine's board shows, in the order of its list."""
    return tuple(map(Path, workspaces.listed(paths.home(os.environ))))
