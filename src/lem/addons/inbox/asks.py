"""The server's part in the tasks' asks at each look of the Inbox (`app/asks/carried.py` and
`app/asks/woken.py`;
`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends" and "His reply when the session
that asked is gone").

The asks are in the tasks' records, not in the Inbox's record of the server, so the look reads
them there. For a task with no live session, it runs the effects an answer owes that are due, and
sends each ask with no receipt as the server, with the ask's own idempotency key. For a task with
a live session, it wakes that session once for each reply of the owner to an ask the session did
not send. An ask the live session sent costs no call. A refusal is one problem line of the look,
and the rest goes on; each call has the time the look has left.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.addons.inbox import effects
from lem.app.asks import carried, woken
from lem.kernel.errors import Refusal
from lem.model.asks import made
from lem.model.owner.need import ENDED
from lem.records.holds import ReleaseHold

if TYPE_CHECKING:
    from lem.addons.inbox.delivery import Delivery
    from lem.app.owner.looking import Looked
    from lem.model.owner.looks import Look, Looks
    from lem.ports.plannotator_messages import Effects

type Live = dict[str, str]


def needs(look: Look) -> bool:
    """Whether the task of `look` has an ask the server may act on: one that owes an effect, or,
    for a task that did not end, one whose questions still wait; never for a task dropped under
    the release stop of an older Lem."""
    task = look.record.task
    if isinstance(task.hold, ReleaseHold):
        return False
    owes = any(ask.due for ask in task.asks)
    if task.status in ENDED:
        return owes
    return owes or any(map(made.waiting, task.asks))


def pending(seen: Looked) -> bool:
    """Whether a task's ask makes a look of the Inbox needed, with nothing else waiting."""
    return any(map(needs, seen.looks))


def acted(delivery: Delivery, *, port: Effects, looks: Looks, live: Live) -> None:
    """Act on each task's asks while the look has time, one problem line for each refusal."""
    for look in looks:
        if not needs(look):
            continue
        if not effects.due(delivery):
            return
        try:
            one(delivery, port, look, live)
        except Refusal as error:
            delivery.problem(error.why)


def one(delivery: Delivery, port: Effects, look: Look, live: Live) -> None:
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


def wake_live(delivery: Delivery, port: Effects, look: Look, claude: str) -> None:
    """The task's live session `claude` is woken once for the owner's replies to the asks it
    did not send."""
    wake = partial(delivery.wake, look.record.task.slug)
    woken.woken(port, delivery.state, look.record, claude, wake)
