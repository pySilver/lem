"""What "busy" and "back" from a reply of the owner's reach when Lem's board server takes them
(`words.py`): every repository of the machine's board, each in no session, so a word wakes each
task's live session (`app/owner/busy_heard.py`)."""

import os
from functools import partial
from pathlib import Path

from lem.app.owner import busy_heard
from lem.app.tasks import alone_reach
from lem.board import machine, workspaces
from lem.kernel import paths


def machine_of() -> busy_heard.Machine:
    """The machine as the server sees it: Lem's home folder, its name, its board's
    repositories, and the reach of a word in each."""
    home = paths.home(os.environ)
    return busy_heard.Machine(
        home=home,
        name=machine.machine_name(),
        checkouts=tuple(map(Path, workspaces.listed(home))),
        bind=partial(alone_reach.served, environ=os.environ),
    )
