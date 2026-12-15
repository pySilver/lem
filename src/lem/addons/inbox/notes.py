"""The owner's notes on the night's and the retro's told files, taken back into their items at
each look of the board server at the Inbox (the plan of 2026-12-05, task 6; criterion 8).

The look asks it after the move of the kept items (`kept_moves.py`), before its early return when
nothing waits (`workspace.tick`), so a quiet repository takes them too, after the night's or the
retro's session has closed. It reads the Inbox only while a told send has an undecided item
(`addons/proposals/notes_open.py`), never for a told file the review thread carried, whose notes
come with the owner's picks (`picks.py`), and only an Inbox that runs: one that does not leaves the
notes for the first look after it starts. The import is `addons/proposals/noting.py`. Each note
written nowhere (its item gone, or started) is one line in the server's log. The step catches its
own fault (the task's decision 19): the look goes on to the merge questions, and the fault, with
the step's name, is the problem of that look's record and one line in the server's log while it
stays the same.
"""

import logging
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import asks_port, client, door, effects
from lem.addons.proposals import notes_open, noting
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.ports.plannotator_threads import Thread
    from lem.store.places import Workspace

LOGGER = logging.getLogger(__name__)
STEP = "the owner's notes"


@dataclass(slots=True)
class Said:
    """The last fault line of each state folder that this process's log has, so that a fault
    that stays is in the log once and not at each look."""

    lines: dict[Path, str] = field(default_factory=dict)

    def new(self, state: Path, line: str | None) -> bool:
        """Keep `line` as the state folder's last fault (None: no fault now); whether it is a
        fault the log does not have yet."""
        before = self.lines.pop(state, None)
        if line is not None:
            self.lines[state] = line
        return line is not None and line != before


SAID = Said()


@dataclass(frozen=True, slots=True)
class Threads:
    """The told threads, read through the look's call of the Inbox."""

    service: client.Inbox

    def thread(self, thread_id: str) -> Thread:
        """The thread `thread_id` with every message."""
        return asks_port.thread_read(self.service, thread_id)


def step(
    where: Workspace, today: dt.date, transport: httpx.BaseTransport | None = None
) -> str | None:
    """Take the owner's notes of the told threads of `where` as notes of `today`: None when
    nothing failed, else the line of the fault, with the step's name."""
    if not where.state.is_dir():
        return None
    try:
        done = imported(where, today, transport)
    except (Fault, Refusal, OSError) as error:
        return failed(where, error.why if isinstance(error, Refusal) else str(error))
    for line in done.skipped:
        LOGGER.warning("lem serve: %s of %s: %s", STEP, where.checkout.name, line)
    if done.problems:
        return failed(where, "; ".join(done.problems))
    SAID.new(where.state, None)
    return None


def imported(
    where: Workspace, today: dt.date, transport: httpx.BaseTransport | None
) -> noting.Imported:
    """The import of the told threads with an undecided item, through the Inbox when it
    runs."""
    opened = notes_open.opened(where.state)
    if not opened:
        return noting.Imported()
    found = door.status()
    if not found.running:
        return noting.Imported()
    with httpx.Client(
        transport=transport, timeout=door.SECONDS, trust_env=False
    ) as http:
        service = client.Inbox(
            opened=found, cwd=where.checkout, http=http, until=effects.deadline()
        )
        return noting.imported(where.state, opened, Threads(service), today)


def failed(where: Workspace, why: str) -> str:
    """The line of the step's fault, which the server's log gets when it is new."""
    name = where.checkout.name
    line = f"{STEP} of {name} failed: {why}"
    if SAID.new(where.state, line):
        LOGGER.warning("lem serve: %s", line)
    return line
