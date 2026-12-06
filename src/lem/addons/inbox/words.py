"""The owner's words in his Inbox at each look of Lem's board server: a reply in a task's thread
whose whole text is "go alone", "go alone, plan only", "with me", "busy" or "back"
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3 and decision 8 of the task;
`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 1).

The step runs once at each look, over every workspace of the machine, before the look of any of
them and also when nothing waits for the owner (`schedule.py`), so a word he sends from his phone
with no question open still reaches the task. It reads the Inbox through the look's own call of
it, one for each workspace, made when that workspace's read starts, and takes the words as
`words_all.py` says, in no session (`words_ears.py`). An Inbox that does not run holds no word to
take.
"""

from functools import partial
from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import client, door, effects, words_all, words_ears

if TYPE_CHECKING:
    from lem.addons.inbox.messages import Door
    from lem.records.base import Moment
    from lem.store.places import Workspace

STEP = "the owner's words"


def ears_of(where: Workspace, found: Door, http: httpx.Client) -> words_ears.Ears:
    """What the take reads and reaches in the workspace `where`, through a call of the Inbox at
    the door `found` whose time starts now."""
    service = client.Inbox(
        opened=found, cwd=where.checkout, http=http, until=effects.deadline()
    )
    return words_ears.served(service, where)


def looked(
    wheres: tuple[Workspace, ...],
    found: Door,
    now: Moment,
    transport: httpx.BaseTransport | None,
) -> tuple[tuple[str, ...], ...]:
    """Take the words of each workspace of `wheres` through the Inbox at the door `found`: why
    each that waits does, or the fault that stopped the take, by the order of `wheres`."""
    with httpx.Client(
        transport=transport, timeout=door.SECONDS, trust_env=False
    ) as http:
        served = tuple(
            (where, partial(ears_of, where, found, http)) for where in wheres
        )
        return words_all.taken_all(served, now)


def line_of(where: Workspace, waits: tuple[str, ...]) -> str | None:
    """The problem line of the workspace `where`'s words: None when nothing failed, else the
    line of the fault, with the step's name."""
    if not waits:
        return None
    listed = "; ".join(waits)
    name = where.checkout.name
    return f"{STEP} of {name}: {listed}"


def steps(
    wheres: tuple[Workspace, ...],
    now: Moment,
    transport: httpx.BaseTransport | None = None,
) -> tuple[str | None, ...]:
    """Take the owner's words in the threads of every workspace of `wheres`: for each, by
    their order, None when nothing failed, else the line of the fault, with the step's name."""
    held = (where for where in wheres if where.state.is_dir())
    present = tuple(dict.fromkeys(held))
    if not present:
        return tuple(None for _ in wheres)
    found = door.status()
    if not found.running:
        return tuple(None for _ in wheres)
    taken = looked(present, found, now, transport)
    by_where = dict(zip(present, taken, strict=True))
    return tuple(line_of(where, by_where.get(where, ())) for where in wheres)
