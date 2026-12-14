"""The owner's repairs at the merge call, for the cases of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 1: a repair of his as
the landing keeps it (`OwnerRepair` in `Landing.repairs`), the span of its builder, and the
moments of the story of the plan's criteria.

A repair goes on a record through the record's JSON, as a record on disk is read: the tip he
asked to repair (`tip`), his own words of what to repair (`what`, none while the question of what
to repair waits), the moment (`at`), the proof of his word (`proof`, an `OwnerWord`), and, when
its builder ended with no commit, the moment and the builder's reason (`ended`, `at` and `why`).
"""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.records.landing.record import Landing
from lem.records.owner_word import OwnerWord
from lem.records.work import Span
from unit.landing.worlds import TIP

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.base import Moment
    from lem.records.record import Record

# His note on his Repair pick, the words of criterion 1.
WHAT = "the map shows two copies of the legend"
# The builder's reason for no commit, the end of criterion 5.
NO_COMMIT = "the map already shows one copy of the legend on this tip"
# The job of the span of the builder of his repair (task 1, `span_forms`, beside `GAP_JOB`).
JOB = "the owner's repair at the merge"
# The commit of the builder of his repair, on top of the tip he asked to repair (`e4f5a6b`).
REPAIRED = "4" * 40


def at(hour: int, minute: int = 0) -> datetime:
    """The moment `hour:minute` of the day of `MOMENT` (10:00)."""
    return MOMENT.replace(hour=hour, minute=minute)


def word(when: Moment) -> OwnerWord:
    """His Repair pick with its note in the task's thread of the Inbox at `when`."""
    return OwnerWord(
        source="reply",
        quote="Repair",
        message=WHAT,
        at=when,
        thread="thread-1",
        reply="reply-1",
    )


def repair(
    when: Moment,
    *,
    what: str | None = WHAT,
    ended: Moment | None = None,
    tip: str = TIP,
) -> dict[str, object]:
    """His repair of `tip` at `when` as the record keeps it: with his words of what to repair
    (`what`; None while the question of what to repair waits), and, with `ended`, its builder
    ended at that moment with no commit, for the reason `NO_COMMIT`."""
    made: dict[str, object] = {
        "tip": tip,
        "at": when,
        "proof": msgspec.to_builtins(word(when)),
    }
    if what is not None:
        made["what"] = what
    if ended is not None:
        made["ended"] = {"at": ended, "why": NO_COMMIT}
    return made


def repaired(record: Record, *repairs: dict[str, object]) -> Record:
    """`record` with his repairs `repairs`, oldest first, read through the landing's JSON as
    Lem reads a record on disk."""
    raw = msgspec.to_builtins(record.landing or Landing())
    assert isinstance(raw, dict)
    written = msgspec.json.encode({**raw, "repairs": list(repairs)})
    landing = msgspec.json.decode(written, type=Landing)
    return replace(record, landing=landing)


def building(record: Record, when: Moment) -> Record:
    """`record` with the span of the builder of his repair begun at `when` and open, as the
    write of his repair with what to repair starts it."""
    span = Span(name="builder", job=JOB, start=when)
    task = replace(record.task, spans=(*record.task.spans, span))
    return replace(record, task=task)
