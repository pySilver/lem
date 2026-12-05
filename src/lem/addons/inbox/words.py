"""The owner's words in his Inbox at each look of Lem's board server: a reply in a task's thread
whose whole text is "go alone", "go alone, plan only", "with me", "busy" or "back"
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3 and decision 8 of the task).

The step runs before the look, also when nothing waits for the owner (`workspace.py`), so a word
he sends from his phone with no question open still reaches the task. It reads the Inbox through
the look's own call of it, and takes the words as `words_taken.py` says, in no session
(`words_ears.py`). An Inbox that does not run holds no word to take.
"""

from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import client, door, effects, words_ears, words_taken
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    from lem.addons.inbox.messages import Door
    from lem.records.base import Moment
    from lem.store.places import Workspace

STEP = "the owner's words"


def looked(
    where: Workspace,
    found: Door,
    now: Moment,
    transport: httpx.BaseTransport | None,
) -> tuple[str, ...]:
    """Take the words through the Inbox at the door `found`: why each that waits does, or the
    fault that stopped the take."""
    try:
        with httpx.Client(
            transport=transport, timeout=door.SECONDS, trust_env=False
        ) as http:
            service = client.Inbox(
                opened=found, cwd=where.checkout, http=http, until=effects.deadline()
            )
            return words_taken.taken(where, words_ears.served(service, where), now)
    except (Fault, Refusal, OSError) as error:
        return (error.why if isinstance(error, Refusal) else str(error),)


def step(
    where: Workspace, now: Moment, transport: httpx.BaseTransport | None = None
) -> str | None:
    """Take the owner's words in the workspace `where`'s threads: None when nothing failed,
    else the line of the fault, with the step's name."""
    if not where.state.is_dir():
        return None
    found = door.status()
    if not found.running:
        return None
    waits = looked(where, found, now, transport)
    if not waits:
        return None
    listed = "; ".join(waits)
    name = where.checkout.name
    return f"{STEP} of {name}: {listed}"
