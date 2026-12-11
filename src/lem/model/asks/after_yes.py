"""Whether an ask's wait counts in the weekly digest's line of the waits past the owner's yes
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 6, decision 13 of the task).

It counts when the ask reached his Inbox after an approval of his own (`by` `owner`) and is no
criteria's ask, so a question written before his yes and first delivered after it counts. A
talk's page (`Ask.at_mac`) never counts: it waits in his Inbox, but it is a question of a talk
with him at the Mac, as it was while it waited in the session, where it had no receipt
(`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`, decision 7 of the task). The
fact is taken at the receipt's write, when it is true, and kept on the ask (`Ask.after_yes`):
the prune that clears an old task's criteria keeps its asks (`store/retention/rules.py`
`cleared`), so it takes nothing from the count.

An ask whose every question was withdrawn while its first send was under way reached his Inbox
with nothing that waited: its withdrawal runs in the command that wrote the receipt
(`model/asks/held.py`). A send the Inbox returned from before (`replayed`) did stand in his Inbox
from its first send, so its wait counts when that first send reached his Inbox after his yes: the
receipt's moment is then the first message's, which may be before it.
"""

from typing import TYPE_CHECKING

from lem.model.asks import made

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.base import Moment
    from lem.records.record import Record

OWNER = "owner"


def his_yes(record: Record, at: Moment | None = None) -> bool:
    """Whether the task's criteria hold an approval of the owner's own, made by `at` when it is
    given."""
    return any(
        one.by == OWNER and (at is None or one.at <= at)
        for one in record.task.criteria.approvals
    )


def after_yes(
    record: Record, ask: Ask, *, replayed: bool, at: Moment | None = None
) -> bool:
    """Whether `ask`, as it is when the Inbox's receipt of it is written, waits on the owner
    after his own yes to the criteria of `record`, and is no criteria's ask and no talk's page;
    with `at`, the moment it reached his Inbox, only after a yes made by then."""
    waited = replayed or made.waiting(ask)
    asked_far = ask.criteria is None and not ask.at_mac
    return asked_far and waited and his_yes(record, at)
