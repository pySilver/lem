"""The calls of one look at the Inbox, each within the time the look has left.

Each call to the Inbox is bounded by the time left (`client.Inbox.until`, one look of
`door.SECONDS` from its start). When the time is up, the effects the look did not reach are
named in the record (`Record.unreached`) and come first at the next look, before those it
reached; so a call that hangs until the bound holds none of the others for more than one look.
`inbox.json` is written whole after each effect that completed (`store.write`), so a look that
stops leaves no half effect.
"""

import time
from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import door
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.addons.inbox.delivery import Delivery
    from lem.addons.inbox.records import Actions, Entry, Look

type InboxAct = Callable[[Entry], None]
type InboxProblem = Callable[[str], None]
type Call = tuple[str, Callable[[], None]]
LATE = "The look at the owner's Inbox ran out of its time; the next look goes on."


def deadline() -> float:
    """The moment (`time.monotonic`) after which a look that starts now makes no call."""
    return time.monotonic() + door.SECONDS


def due(delivery: Delivery) -> bool:
    """Whether the look has time for one more call; says so once when it has none."""
    if time.monotonic() < delivery.service.until:
        return True
    if LATE not in delivery.problems:
        delivery.problem(LATE)
    return False


def applied(delivery: Delivery, steps: Actions, look: Look) -> None:
    """Make each call while the look has time, and name the ones it does not reach."""
    calls = ordered(delivery, steps, look)
    for index, (_, call) in enumerate(calls):
        if not due(delivery):
            left = tuple(key for key, _ in calls[index:])
            delivery.save(msgspec.structs.replace(delivery.saved, unreached=left))
            return
        call()
    delivery.save(msgspec.structs.replace(delivery.saved, unreached=()))


def ordered(delivery: Delivery, steps: Actions, look: Look) -> list[Call]:
    """Retry, recover, withdraw and send: the ones the last look did not reach first."""
    retry = delivery.send
    recover = partial(recovered, delivery, look)
    calls: list[Call] = [
        *(
            (one.wait.key, partial(attempt, delivery.problem, retry, one))
            for one in steps.retry
        ),
        *(
            (one.wait.key, partial(attempt, delivery.problem, recover, one))
            for one in steps.recover
        ),
        *(
            (one.wait.key, partial(delivery.withdraw, one, look))
            for one in steps.withdraw
        ),
        *((wait.key, partial(delivery.new, wait)) for wait in steps.send),
    ]
    before = frozenset(delivery.saved.unreached)
    calls.sort(key=lambda call: call[0] not in before)
    return calls


def recovered(delivery: Delivery, look: Look, entry: Entry) -> None:
    """Send the pending plan message `entry` again with its first payload and key, which
    gives the first message when the Inbox took it, then withdraw the message of that receipt;
    a send that fails keeps the entry for the next look (`rules.pending`)."""
    delivery.send(entry)
    sent = next(
        (one for one in delivery.saved.entries if one.wait.key == entry.wait.key), None
    )
    if sent is not None and sent.sent is not None:
        delivery.withdraw(sent, look)


def attempt(report: InboxProblem, act: InboxAct, entry: Entry) -> None:
    """A failed effect leaves its saved entry in place."""
    try:
        act(entry)
    except Refusal as error:
        report(error.why)
