"""The server's part in the tasks' asks at each look of the Inbox (`app/asks/carried.py`,
`app/asks/woken.py`).

The asks are in the tasks' records, not in the Inbox's record of the server, so the look reads
them there. For a task with no live session, it runs the effects an answer owes that are due,
and sends each ask with no receipt as the server, with the ask's own idempotency key. For a task
with a live session, it wakes that session once for each reply of the owner to an ask the
session did not send. An ask the live session sent costs no call. After all of that, and after
the wakes of the start again (`again_wakes.stepped`), for an answered task whose session is gone
(`Session.gone`), it takes the owner's pick of its choice from his Inbox
(`app/asks/ended_take.py`, `picks`), so those reads take no time from the work before. A refusal
is one problem line of the look, and the rest goes on; each call has the time the look has left.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.addons.inbox import effects
from lem.app.asks import carried, ended_take, woken
from lem.kernel.errors import Refusal
from lem.model.asks import made
from lem.model.owner.need import ENDED
from lem.records.holds import ReleaseHold

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from lem.addons.inbox.delivery import Delivery
    from lem.app.owner.looking import Looked
    from lem.model.owner.looks import Look, Looks
    from lem.ports.plannotator_messages import Effects

type Live = dict[str, str]
# The problem line of a task whose pick the server cannot take while the Inbox does not run.
SHUT = (
    "Lem cannot read the Inbox thread of {slug}, whose session ended, while the Inbox does "
    "not run: the owner's pick there stays untaken until a later look"
)


def needs(look: Look) -> bool:
    """Whether the task of `look` has an ask the server may act on: one that owes an effect, a
    choice of an answered task whose session is gone (`takes`), or, for a task that did not
    end, one whose questions still wait; never for a task dropped under the release stop of an
    older Lem."""
    task = look.record.task
    if isinstance(task.hold, ReleaseHold):
        return False
    owes = any(ask.due for ask in task.asks)
    if task.status in ENDED:
        return owes or takes(look)
    return owes or any(map(made.waiting, task.asks))


def takes(look: Look) -> bool:
    """Whether the server takes the owner's pick for the task of `look`: an answered task with
    a choice in his Inbox (`ended_take.waits`), whose session Lem no longer counts as its
    carrier; a session it cannot tell (None) is not gone."""
    session = look.session
    if session is None or not session.gone:
        return False
    return not isinstance(look.record.task.hold, ReleaseHold) and ended_take.waits(
        look.record
    )


def untaken(looks: Looks) -> tuple[str, ...]:
    """The problem line of each task the server would take a pick for, while the Inbox does not
    run."""
    slugs = (one.record.task.slug for one in looks if takes(one))
    return tuple(SHUT.format(slug=slug) for slug in slugs)


def pending(seen: Looked) -> bool:
    """Whether a task's ask makes a look of the Inbox needed, with nothing else waiting."""
    return any(map(needs, seen.looks))


def acted(delivery: Delivery, *, port: Effects, looks: Looks, live: Live) -> None:
    """Act on each task's asks while the look has time, one problem line for each refusal."""
    ran(delivery, filter(needs, looks), partial(one, delivery, port, live))


def picks(delivery: Delivery, *, port: Effects, looks: Looks) -> None:
    """Take the owner's picks of the answered tasks whose sessions are gone, in the order of
    `looks`, while the look has time, after all of today's work of the look; one problem line
    for each refusal."""
    ran(delivery, filter(takes, looks), partial(taken, delivery, port))


def ran(delivery: Delivery, looks: Iterable[Look], act: Callable[[Look], None]) -> None:
    """`act` on each of `looks` while the look has time, one problem line for each
    refusal."""
    for look in looks:
        if not effects.due(delivery):
            return
        try:
            act(look)
        except Refusal as error:
            delivery.problem(error.why)


def one(delivery: Delivery, port: Effects, live: Live, look: Look) -> None:
    """With no live session: the effects due, then the send of each ask with no receipt, as
    the server. With one whose name is known (`live.py`): the wake for the owner's replies to
    the asks it did not send."""
    session = look.session
    ended = look.record.task.status in ENDED
    if ended or session is None or not session.live:
        alone(delivery, port, look)
        return
    claude = live.get(look.record.task.slug)
    if claude:
        wake_live(delivery, port, look, claude)


def alone(delivery: Delivery, port: Effects, look: Look) -> None:
    """The task has no live session, or it ended: its effects due, then, for a task that did not
    end, its asks with no receipt, sent as the server; each effect that failed is a problem
    line."""
    record = look.record
    if record.task.status in ENDED:
        failed = carried.owed(port, delivery.state, record)
    else:
        failed = carried.unsent(port, delivery.state, record, delivery.now)
    for why in failed:
        delivery.problem(why)


def taken(delivery: Delivery, port: Effects, look: Look) -> None:
    """The owner's pick of the answered task of `look` taken from his Inbox, then what it owes;
    each effect that failed is a problem line."""
    for why in carried.taken(port, delivery.state, look.record):
        delivery.problem(why)


def wake_live(delivery: Delivery, port: Effects, look: Look, claude: str) -> None:
    """The task's live session `claude` is woken once for the owner's replies to the asks it
    did not send."""
    wake = partial(delivery.wake, look.record.task.slug)
    woken.woken(port, delivery.state, look.record, claude, wake)
