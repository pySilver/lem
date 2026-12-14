"""The owner's picks on the questions of a repository's review, read from its review thread at each
look of the board server at the Inbox (`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task
4; decision 12 of `docs/plans/2026-12-13-periodic-review-one-message.md`).

The look asks it after the owner's notes, before its early return when nothing waits
(`before.py`), so a quiet repository takes his Keep or Drop too, between two retros. It reads the
Inbox only while a review that is not closed holds a question with a key and no saved answer
(`review_picks.reads`), and only an Inbox that runs: one that does not leaves the picks for the
first look after it starts, or for `lem proposals review`. The read and its writes are
`addons/proposals/review_picks.py`. Each answer saved as not taken is one line in the server's log,
with why; the next look finds it saved and says it no more. The step catches its own fault, as the
owner's notes do (`notes.py`): the look goes on, and the fault, with the step's name, is the
problem of that look's record and one line in the server's log while it stays the same.
"""

import logging
from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import client, digest_store, door, effects, notes
from lem.addons.proposals import review_picks
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    import datetime as dt

    from lem.store.places import Workspace

LOGGER = logging.getLogger(__name__)
STEP = "the owner's picks"
SAID = digest_store.Said()


def step(
    where: Workspace, today: dt.date, transport: httpx.BaseTransport | None = None
) -> str | None:
    """Take the owner's picks of the review thread of `where` as picks of `today`: None when
    nothing failed, else the line of the fault, with the step's name."""
    if not where.state.is_dir():
        return None
    try:
        done = taken(where, today, transport)
    except (Fault, Refusal, OSError) as error:
        return failed(where, error.why if isinstance(error, Refusal) else str(error))
    for one in done.not_taken:
        LOGGER.warning(
            "lem serve: %s of %s: the answer on %s was not taken: %s",
            STEP,
            where.checkout.name,
            one.finding,
            one.why,
        )
    SAID.new(where.state, None)
    return None


def taken(
    where: Workspace, today: dt.date, transport: httpx.BaseTransport | None
) -> review_picks.Taken:
    """The read of the owner's picks of `where`, through the Inbox when it runs; none when no
    review waits for a pick."""
    if not review_picks.reads(where.state):
        return review_picks.Taken()
    found = door.status()
    if not found.running:
        return review_picks.Taken()
    with httpx.Client(
        transport=transport, timeout=door.SECONDS, trust_env=False
    ) as http:
        service = client.Inbox(
            opened=found, cwd=where.checkout, http=http, until=effects.deadline()
        )
        return review_picks.taken(notes.Threads(service), where.state, today)


def failed(where: Workspace, why: str) -> str:
    """The line of the step's fault, which the server's log gets when it is new."""
    name = where.checkout.name
    line = f"{STEP} of {name} failed: {why}"
    if SAID.new(where.state, line):
        LOGGER.warning("lem serve: %s", line)
    return line
