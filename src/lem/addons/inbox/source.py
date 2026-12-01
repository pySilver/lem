"""The waits of the workspace, with the session that can receive their answers."""

from typing import TYPE_CHECKING

from lem.addons.inbox import cards, merges
from lem.app.asking.shape import Card
from lem.model.owner import need, waiting
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.owner.looking import Looked

from lem.addons.inbox.records import Wait
from lem.model.owner.looks import Look, Row
from lem.records.base import Moment

OWN_NOTE = frozenset(("session", "stopped", "after_dropped"))
# The rows the Inbox never sends: a merge review, which goes as the question of its merge, and a
# careful change the merge agent merged, a read with no answer.
UNSENT = frozenset(("review", "merged"))
type Live = dict[str, str]
type Facts = tuple[RowFacts, ...]


class RowFacts(Frozen, frozen=True, kw_only=True):
    """One owner's wait and the board facts needed to describe it, and a card's page as its
    session saved it."""

    row: Row
    look: Look
    claude: str | None
    now: Moment
    card: Card | None = None

    @classmethod
    def of(cls, row: Row, seen: dict[str, Look], live: Live, now: Moment) -> RowFacts:
        """Read a row beside its task and the task's current Claude Code id."""
        slug = row.task
        claude = live.get(slug)
        return cls(row=row, look=seen[slug], claude=claude, now=now)


def facts(looked: Looked, live: Live, now: Moment) -> Facts:
    """The rows the Inbox can carry, each beside its task."""
    present = waiting.rows(looked.looks, away=looked.presence.away, now=now)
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


def wait_of(found: RowFacts) -> Wait | None:
    """A live session answers. A note explains where the owner answers instead."""
    row = found.row
    review = merges.review_of(found)
    asks = (
        row.kind not in OWN_NOTE
        and not row.say
        and (row.kind != "merge" or review is not None)
        and (row.kind != "card" or cards.askable(found.card))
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
