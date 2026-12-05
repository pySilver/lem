"""What `lem owner busy` and `lem owner back` read of this machine: its name, as its board names
it, and the repositories its board shows (`board/workspaces.py`); and the take of the owner's
words from his Inbox that `lem ask show` and `lem ask took --inbox` run first
(`app/owner/heard.py`), whose "busy" and "back" reach the same repositories.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.owner import busy_heard, heard_inbox
from lem.app.sessions import here
from lem.app.tasks import alone_reach
from lem.board import machine, workspaces
from lem.kernel import paths

if TYPE_CHECKING:
    from lem.app.owner.heard import Taken
    from lem.ports.plannotator import Plannotator


def name() -> str:
    """This machine's short host name, as the board names it."""
    return machine.machine_name()


def checkouts() -> tuple[Path, ...]:
    """The main checkouts the machine's board shows, in the order of its list."""
    return tuple(map(Path, workspaces.listed(paths.home(os.environ))))


def reach_of(folder: Path) -> alone_reach.Reach:
    """What a word reaches in the repository of `folder`, with the command's environment."""
    return alone_reach.bound(folder, os.environ)


def machine_of() -> busy_heard.Machine:
    """What "busy" and "back" reach from a command of this machine."""
    return busy_heard.Machine(
        home=paths.home(os.environ),
        name=name(),
        checkouts=checkouts(),
        bind=reach_of,
    )


def words_of(folder: Path, slug: str, inbox: Plannotator) -> Taken:
    """The take of the owner's words in the task `slug`'s threads, from a command of the task's
    session in `folder`."""
    reach = alone_reach.Reach(here=here.bound(folder), inbox=inbox)
    return heard_inbox.from_inbox(reach, machine_of(), slug)
