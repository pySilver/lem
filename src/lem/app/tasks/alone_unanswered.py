"""The two acts around the one write of the owner's word whose call may give no answer
(`Unanswered`: a call that timed out, or words no port reads; `alone_acts.py`, `alone_one.py`).

The sweep of "busy" reads his replies by `taken`: a read that gives no answer leaves that task with
why, and the sweep goes on with the next. Every word wakes the session by `woke`, the sweep's and
a typed one's: a wake that gives no answer after the write is said as why, and the word stays
said (`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 1, and decision 2 of its plan
talk).
"""

from typing import TYPE_CHECKING

from lem.app.tasks import alone_acts
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.app.tasks.alone_reach import Reach
    from lem.model.task import alone_word

# A wake after the write: whether the session got the line, and why not when the wake gave no
# answer.
type Wake = tuple[bool, str | None]


def taken(reach: Reach, slug: str, word: alone_word.Word) -> alone_acts.Replies | str:
    """What runs before the write, as `alone_acts.before`; `SLUG: WHY` when the Inbox gave no
    answer."""
    try:
        return alone_acts.before(reach, slug, word)
    except Unanswered as unanswered:
        return f"{slug}: {unanswered}"


def woke(here: Here, slug: str, now: datetime) -> Wake:
    """Wake the task's live session, as `alone_acts.woken`: whether it got the line, and why the
    wake gave no answer, when it gave none; that wake is on record as missed, and the board's
    server sends it again (`app/sessions/owner_wake.py`)."""
    return alone_acts.woken(here, slug, now)
