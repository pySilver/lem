"""The waits of the workspace, with the session that can receive their answers.

The interview's and the criteria's holds make no message of their own (`shaped`): the task's
session asks the owner with its own ask: in a talk a line or the criteria in the session and a
page in the task's Inbox thread, shown over the session, and every ask in his Inbox otherwise
(`model/asks/place.py`); so no note "SLUG waits for the owner." with an empty box goes out for
them. A hold of a request or an order put in a talk makes none either, now or later: its
question waits in the task's session, as the hold's `place` keeps it from the moment it was put,
whatever word comes after, until a move takes it to his Inbox while he is away from the Mac, in
the task's moved ask (`moves.py`), whose message asks it there. Each other row keeps its
message.

A plan's wait carries the digest of the lead's summary in the task's folder (`plan-summary.md`),
so that a summary that `lem task plan-waits` changed while the plan waits replaces the message
the owner reads, as a new review does for a merge.
"""

import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.addons.inbox import documents, merges, review_hold
from lem.model.asks import place, place_kept
from lem.model.criteria.waits import WAITING
from lem.model.landing import waits_for
from lem.model.owner import need, waiting
from lem.records.base import Frozen
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.app.owner.looking import Looked
    from lem.model.owner.looks import Rows
    from lem.records.record import Record
    from lem.records.task import Task

from lem.addons.inbox.records import Wait
from lem.model.owner.looks import Look, Row
from lem.records.base import Moment

OWN_NOTE = frozenset(("session", "stopped", "after_dropped"))
# The rows of the owner's hold: of the criteria, and of his other waits (`model/owner/held.py`).
HELD = frozenset(("criteria", "held"))
# The rows the Inbox never sends: a merge review, which goes as the question of its merge, and
# an answered task's choice, which its session's ask put in the Inbox as its one message.
UNSENT = frozenset(("review", "choice"))
type Live = dict[str, str]
type Facts = tuple[RowFacts, ...]


class RowFacts(Frozen, frozen=True, kw_only=True):
    """One owner's wait and the board facts needed to describe it: of a plan's row, the digest
    of the lead's summary in its task's folder (`documents.summary_digest`)."""

    row: Row
    look: Look
    claude: str | None
    now: Moment
    summary_digest: str | None = None

    @classmethod
    def of(
        cls,
        row: Row,
        seen: dict[str, Look],
        live: Live,
        now: Moment,
        folder: documents.Folder,
    ) -> RowFacts:
        """Read a row beside its task, the task's current Claude Code id and, of a plan's
        row, the lead's summary in the task's folder `folder(slug)`."""
        slug = row.task
        planned = row.kind == "plan"
        named = documents.summary_digest(folder(slug)) if planned else None
        return cls(
            row=row,
            look=seen[slug],
            claude=live.get(slug),
            now=now,
            summary_digest=named,
        )


def facts(looked: Looked, live: Live, now: Moment, folder: documents.Folder) -> Facts:
    """The rows the Inbox can carry, each beside its task, whose folder is `folder(slug)`."""
    present = rows_of(looked, now)
    by_task = {look.record.task.slug: look for look in looked.looks}
    eligible = eligible_rows(present, by_task)
    return tuple(RowFacts.of(row, by_task, live, now, folder) for row in eligible)


def eligible_rows(present: Rows, seen: dict[str, Look]) -> Rows:
    """The review stop asks in its own right, and a hold that waits for a release of Lem or
    for the owner's step keeps its row as the stop does (`kept`); one session note stands for
    other waits."""
    session_kinds = {"session", "stopped"}
    missing = {row.task for row in present if row.kind in session_kinds}
    stopped = {
        row.task
        for row in present
        if row.kind == "blocked" and kept(seen[row.task].record)
    }
    sent_rows = (row for row in present if row.kind not in UNSENT)
    return tuple(
        row
        for row in sent_rows
        if (row.task in stopped and row.kind == "blocked")
        or (
            row.task not in stopped
            and (row.task not in missing or row.kind in session_kinds)
        )
    )


def kept(record: Record) -> bool:
    """Whether the block of `record` keeps its row in place of the note of a session the
    task lacks: the review's stop, or a hold that waits for a release of Lem or for the
    owner's step, whose note then says that no session runs (`note.lacks`)."""
    held = waits_for.held(record.task) is not None
    return held or review_hold.current(record) is not None


def shaped(row: Row, task: Task) -> bool:
    """Whether `row` of `task` is the interview's or the criteria's hold, which the task's
    session asks with its own ask, or the hold of a request or an order put in a talk, which
    waits in the session: no message of the server's goes out for it."""
    hold = task.hold
    if not isinstance(hold, OwnerHold) or row.kind not in HELD:
        return False
    in_session = hold.on in place_kept.ON_HOLD and hold.place == place.IN_SESSION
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
    """A live session can take an answer. A review stop asks even without a session.
    Other waits get a note then. The interview's and criteria's waits go through `shaped`. A
    merge asks on the merge agent's review; the question of what to repair asks with none
    (`merges.repairs`). A note during a pull request edit keeps the review digest so
    the look can recognize a question it already sent."""
    if shaped(found.row, found.look.record.task):
        return None
    row = found.row
    review = merges.review_of(found)
    asks = (
        row.kind not in OWN_NOTE
        and not row.say
        and (row.kind != "merge" or review is not None or merges.repairs(found))
        and not pane_note(found)
    )
    stop = review_hold.review(found) if asks else None
    if asks and stop is None and still_opening(found):
        return None
    return Wait(
        key=row.key,
        task=row.task,
        kind=row.kind,
        since=row.since,
        asks=asks,
        session=found.claude if asks else None,
        tip=merges.tip_of(found),
        review_digest=merges.identity(review or merges.review_of(found, sent=True)),
        summary_digest=found.summary_digest,
        stop_round=stop[0].round if stop else None,
    )


def pane_note(found: RowFacts) -> bool:
    """Whether the row is the hold of the reviewer's prompt, which the owner answers in the
    reviewer's pane, never in a session: a note that names the pane, which asks nothing."""
    task = found.look.record.task
    return found.row.kind == "blocked" and waits_for.prompt_of(task) is not None


def still_opening(found: RowFacts) -> bool:
    """Wait for the hook that names the live session."""
    session = found.look.session
    if session is None or not session.live or found.claude:
        return False
    return found.now - session.since < need.GRACE


@dataclass
class Judged:
    """The rows of what waits (`waiting.rows`) of the last look and moment judged: a pure
    function of the look's tasks and the moment, which one pass of the Inbox look reads three
    times (`workspace.watched`, `snapshot.look_of`, `facts`). The look is held, so no other
    look is made again under its identity."""

    last: Last | None = None
    lock: threading.Lock = field(default_factory=threading.Lock)

    def of(self, looked: Looked, now: Moment) -> Rows:
        """The rows of `looked` at `now`, judged again unless this look at this moment was."""
        with self.lock:
            last = self.last
        if last is not None and same_look(last, looked, now):
            return last[2]
        found = waiting.rows(looked.looks, now=now)
        with self.lock:
            self.last = (looked, now, found)
        return found


def same_look(last: Last, looked: Looked, now: Moment) -> bool:
    """Whether `last` holds the very look `looked`, judged at `now`."""
    return last[0] is looked and last[1] == now


# A look, the moment its rows were judged at, and the rows.
type Last = tuple[Looked, Moment, Rows]
JUDGED = Judged()


def rows_of(looked: Looked, now: Moment) -> Rows:
    """Every row of what waits for the owner in the look `looked` at `now`, in the list's
    order, as `waiting.rows` gives them, judged once for a look at one moment."""
    return JUDGED.of(looked, now)
