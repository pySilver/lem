"""The move of the kept items that release 0.4.34 wrote into the backlog folder, first at each
look of the board server at the Inbox (`workspace.tick`; the move is
`addons/proposals/kept_moved.py`).

It reads `review/findings.json` of the state folder alone, with no read of the Inbox, and writes
only while a finding the owner kept names its item in `.lem/state/backlog`, so a look after the
move writes nothing. Each item it moves is one line in the server's log. An item it cannot move
stays where it is, and why is the step's line, which the server's log gets once while it stays the
same. The step catches its own fault, as the owner's notes do (`notes.py`): the look goes on, and
the fault, with the step's name, is the problem of that look's record and one line in the
server's log while it stays the same.
"""

import logging
from typing import TYPE_CHECKING

from lem.addons.inbox import notes
from lem.addons.proposals import kept_moved
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    from lem.store.places import Workspace

LOGGER = logging.getLogger(__name__)
STEP = "the move of the kept items"
SAID = notes.Said()


def step(where: Workspace) -> str | None:
    """Move the kept items of release 0.4.34 of `where` into its backlog folder: None when
    nothing failed, else the line of the fault, with the step's name."""
    if not where.state.is_dir():
        return None
    try:
        done = kept_moved.moved(where.state)
    except (Fault, Refusal, OSError) as error:
        return failed(where, error.why if isinstance(error, Refusal) else str(error))
    for path in done.moved:
        LOGGER.warning(
            "lem serve: %s of %s: the owner's kept item is in %s now",
            STEP,
            where.checkout.name,
            path,
        )
    refused = "; ".join(done.refused) or None
    if SAID.new(where.state, refused):
        LOGGER.warning("lem serve: %s of %s: %s", STEP, where.checkout.name, refused)
    return None


def failed(where: Workspace, why: str) -> str:
    """The line of the step's fault, which the server's log gets when it is new."""
    name = where.checkout.name
    line = f"{STEP} of {name} failed: {why}"
    if SAID.new(where.state, line):
        LOGGER.warning("lem serve: %s", line)
    return line
