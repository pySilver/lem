"""The owner's picks on the scan's review in Lem's home folder, read at each pass of the board
server's look at the Inbox, after the repositories (`schedule.cycle`;
`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 4; decision 12 of
`docs/plans/2026-12-13-periodic-review-one-message.md`).

The look reads `review/sent.json` of Lem's home folder, and reads nothing more and writes nothing
when that file is not there, nor makes a folder. It reads the Inbox only while a question of the
home review waits for a pick (`review_picks.reads`), one read of one thread, and only an Inbox that
runs, through a call bound to Lem's home folder, the Inbox project of the home review; with no read
of the Inbox it still writes each answer that waited for a checkout that reads now
(`addons/scan/picks.py`, `waited`). Each answer saved as not taken, or as waiting for its checkout,
is one line in the server's log, with why; the next look finds it saved and says it no more. The
step catches its own fault, as the repository's picks do (`picks.py`): the fault, with the step's
name, is the home look's problem line and one line in the server's log while it stays the same.
"""

import logging
from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import client, digest_store, door, effects, notes
from lem.addons.proposals import review_picks, review_sent
from lem.addons.scan import picks
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

LOGGER = logging.getLogger(__name__)
STEP = "the owner's picks on the scan's review"
SAID = digest_store.Said()


def step(
    home: Path, today: dt.date, transport: httpx.BaseTransport | None = None
) -> str | None:
    """Take the owner's picks of the home review of Lem's home folder `home` as picks of
    `today`: None when nothing failed, else the line of the fault, with the step's name."""
    if not review_sent.path_of(home).is_file():
        return None
    try:
        done = taken(home, today, transport)
    except (Fault, Refusal, OSError) as error:
        return failed(home, error.why if isinstance(error, Refusal) else str(error))
    for one in done.not_taken:
        LOGGER.warning(
            "lem serve: %s: the answer on %s in %s was not taken: %s",
            STEP,
            one.finding,
            one.checkout,
            one.why,
        )
    SAID.new(home, None)
    return None


def taken(
    home: Path, today: dt.date, transport: httpx.BaseTransport | None
) -> review_picks.Taken:
    """The read of the owner's picks of the home review of `home`, through the Inbox bound to
    `home` when a question waits for a pick and the Inbox runs; else only the answers that
    wait for their checkout."""
    if not review_picks.reads(home):
        return picks.waited(home, today)
    found = door.status()
    if not found.running:
        return picks.waited(home, today)
    with httpx.Client(
        transport=transport, timeout=door.SECONDS, trust_env=False
    ) as http:
        service = client.Inbox(
            opened=found, cwd=home, http=http, until=effects.deadline()
        )
        return picks.taken(notes.Threads(service), home, today)


def failed(home: Path, why: str) -> str:
    """The line of the step's fault, which the server's log gets when it is new."""
    line = f"{STEP} failed: {why}"
    if SAID.new(home, line):
        LOGGER.warning("lem serve: %s", line)
    return line
