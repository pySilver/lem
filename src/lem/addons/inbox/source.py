"""The waits of the workspace, with the session that can receive their answers.

The interview's and the criteria's holds make no message of their own (`shaped`): the task's
session asks the owner with its own ask, in the session in a talk and in his Inbox otherwise
(`model/asks/place.py`); so no note "SLUG waits for the owner." with an empty box goes out for
them. A hold of a request or an order put in a talk makes none either, now or later: its question
waits in the task's session, as the hold's `place` keeps it from the moment it was put, whatever
word comes after (`docs/plans/2026-12-05-one-question-one-place.md`, criterion 1). Each other row
keeps its message.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import merges
from lem.model.criteria.waits import WAITING
from lem.model.owner import need, waiting
from lem.records.base import Frozen
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.app.owner.looking import Looked
    from lem.records.task import Task

from lem.addons.inbox.records import Wait
from lem.model.owner.looks import Look, Row
from lem.records.base import Moment

OWN_NOTE = frozenset(("session", "stopped", "after_dropped"))
# The rows of the owner's hold: of the criteria, and of his other waits (`model/owner/held.py`).
HELD = frozenset(("criteria", "held"))
# The holds of a request or an order, whose question waits where the hold's `place` says.
PLACED = frozenset(("request", "order"))
# The rows the Inbox never sends: a merge review, which goes as the question of its merge.
UNSENT = frozenset(("review",))
type Live = dict[str, str]
type Facts = tuple[RowFacts, ...]


class RowFacts(Frozen, frozen=True, kw_only=True):
    """One owner's wait and the board facts needed to describe it."""

    row: Row
    look: Look
    claude: str | None
    now: Moment

    @classmethod
    def of(cls, row: Row, seen: dict[str, Look], live: Live, now: Moment) -> RowFacts:
        """Read a row beside its task and the task's current Claude Code id."""
        slug = row.task
        claude = live.get(slug)
        return cls(row=row, look=seen[slug], claude=claude, now=now)


def facts(looked: Looked, live: Live, now: Moment) -> Facts:
    """The rows the Inbox can carry, each beside its task."""
    present = waiting.rows(looked.looks, now=now)
    by_task = {look.record.task.slug: look for look in looked.looks}
    eligible = eligible_rows(present)
    return tuple(RowFacts.of(row, by_task, live, now) for row in eligible)


def eligible_rows(present: tuple[Row, ...]) -> tuple[Row, ...]:
    """One session note stands for any other waits of that task."""
    session_kinds = {"session", "stopped"}
    missing = {row.task for row in present if row.kind in session_kinds}
    sent_rows = (row for row in present if row.kind not in UNSENT)
    return tuple(
        row for row in sent_rows if row.task not in missing or row.kind in session_kinds
    )


def shaped(row: Row, task: Task) -> bool:
    """Whether `row` of `task` is the interview's or the criteria's hold, which the task's
    session asks with its own ask, or the hold of a request or an order put in a talk, which
    waits in the session: no message of the server's goes out for it."""
    hold = task.hold
    if not isinstance(hold, OwnerHold) or row.kind not in HELD:
        return False
    in_session = hold.on in PLACED and hold.place == "session"
    return hold.on in WAITING or in_session


def shaped_rows(
    present: tuple[Row, ...], seen: Looked
) -> frozenset[tuple[str, Moment]]:
    """The key and the moment of each row of `present` that is the interview's or the
    criteria's hold, which makes no message."""
    tasks = {look.record.task.slug: look.record.task for look in seen.looks}
    shaping = (row for row in present if shaped(row, tasks[row.task]))
    return frozenset((row.key, row.since) for row in shaping)


def wait_of(found: RowFacts) -> Wait | None:
    """A live session answers. A note explains where the owner answers instead. The
    interview's and the criteria's holds wait for no message (`shaped`)."""
    if shaped(found.row, found.look.record.task):
        return None
    row = found.row
    review = merges.review_of(found)
    asks = (
        row.kind not in OWN_NOTE
        and not row.say
        and (row.kind != "merge" or review is not None)
    )
    if asks and still_opening(found):
        return None
    return Wait(
        key=row.key,
        task=row.task,
        kind=row.kind,
        since=row.since,
        asks=asks,
        session=found.claude if asks else None,
        tip=merges.tip_of(found),
        review_digest=merges.identity(review),
    )


def still_opening(found: RowFacts) -> bool:
    """Wait for the hook that names the live session."""
    session = found.look.session
    if session is None or not session.live or found.claude:
        return False
    return found.now - session.since < need.GRACE
