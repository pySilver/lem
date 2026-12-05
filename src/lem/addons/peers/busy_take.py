"""The take of the owner's "busy" or "back" that a joined machine said
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 9, task 4).

A machine takes a joined machine's word as `lem owner busy` or `lem owner back` takes it there
(`app/owner/busy.py`), in each repository of its own board: for "busy" the merge marks, then the
file, then the sweep; for "back" the file. The word keeps the machine that heard it first. An
equal or older word changes nothing, so a word that comes back from the machine it went to writes
nothing, and the newest word holds whatever the order in which the two machines look.
"""

from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.owner import busy as owner_busy
from lem.app.tasks import alone_reach
from lem.board import workspaces
from lem.records.busy import Busy
from lem.store import busy

if TYPE_CHECKING:
    from starlette.datastructures import State

    from lem.app.owner.busy_repos import Binder

# Take a word of a joined machine's: whether it was newer, and so taken.
type Take = Callable[[Busy], bool]


def newer(one: Busy | None, other: Busy | None) -> bool:
    """Whether the word `one` is newer than the word `other`; no word is older than any."""
    if one is None:
        return False
    return other is None or one.at > other.at


def taken(home: Path, bind: Binder, heard: Busy) -> bool:
    """Take the word `heard` of a joined machine when it is newer than this machine's, as the
    owner's command takes it here, in each repository of this machine's board; whether it was
    newer."""
    if not newer(heard, busy.read(home)):
        return False
    checkouts = tuple(map(Path, workspaces.listed(home)))
    if heard.word == "busy":
        owner_busy.busied(home, checkouts, heard, bind)
    else:
        owner_busy.backed(home, checkouts, heard)
    return True


def by_state(state: State, heard: Busy) -> bool:
    """Take the word `heard` of a joined machine by the board server whose app's state is
    `state`, with its Lem's home folder and its environment: each repository in no session, as
    the server takes a word from the Inbox (`alone_reach.served`)."""
    bind = partial(alone_reach.served, environ=state.environ)
    return taken(state.home, bind, heard)
