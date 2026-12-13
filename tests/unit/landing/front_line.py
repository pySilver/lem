"""Records of the merge line for the cases of the server's run of the front
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`): open tasks the owner
approved or the merge agent cleared, a round at the front of the line, a line of the server's
run in the journal (its start line `begin.FRONT`, a stop line of `merge_front`), and the board's
look at a task that holds the front.

An approved task here has no read of the merge agent, and a cleared one has no approval of the
owner, so that each waits in the line by the moment of its one authority."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import green_proof
from lem.model.owner.looks import Look, MergeBasis
from lem.records.journal.merge import LandAgain
from lem.records.journal.task import StateNoted
from unit.landing.merges import MOVED, MOVED_TREE, opened
from unit.landing.test_review_stop_front import approved, named
from unit.landing.worlds import BASED, CHECKED, MOMENT, PROPOSED, READ, STARTED, TIP

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.record import Record

EXPORT = "export-notes"
GIFT = "gift-note"
REPORT = "report-pdf"
# `t2`, the tip of `export-notes` rebased onto `MOVED` (`b2`), and the tip of a builder's repair.
REBASED = "2" * 40
REPAIRED = "6" * 40


def at(hour: int, minute: int = 0) -> datetime:
    """The moment `hour:minute` of the day of `MOMENT` (10:00)."""
    return MOMENT.replace(hour=hour, minute=minute)


def waiting(slug: str, when: datetime, **landing: object) -> Record:
    """The open task `slug`, green, its checks passed on origin's base before the move, with no
    read of the merge agent, and the owner's approval of its proposed tip since `when`."""
    return approved(named(opened(reads=(), **landing), slug), when)


def cleared(slug: str, when: datetime, **landing: object) -> Record:
    """The open task `slug`, green, its checks passed on origin's base before the move, and the
    merge agent's read of its proposed tip there at `when` saying merge; the owner approved
    nothing."""
    read = replace(READ, at=when)
    return named(opened(reads=(read,), **landing), slug)


def in_round(record: Record, began: datetime, line: str | None = None) -> Record:
    """The record in a new round begun at `began`, landing and preparing, with no rebase of the
    round yet; with `line`, the round's move to `landing` names it (the server's start line
    `begin.FRONT`)."""
    landing = record.landing
    assert landing is not None
    number = landing.round + 1
    moved = replace(
        landing,
        round=number,
        relands=landing.relands + 1,
        phase="preparing",
        started=replace(STARTED, round=number, at=began),
    )
    counted = LandAgain(at=began, round=number, relands=moved.relands)
    noted = () if line is None else (StateNoted(at=began, status="landing", line=line),)
    task = replace(record.task, status="landing", since=began)
    journal = (*record.journal, counted, *noted)
    return replace(record, task=task, landing=moved, journal=journal)


def rebased(
    record: Record,
    when: datetime,
    *,
    tip: str = REBASED,
    base: str = MOVED,
    carried: bool = True,
) -> Record:
    """The record with its branch rebased onto `base` at `when` into `tip`, the review carried
    over the clean rebase, or with `carried` false not."""
    landing = record.landing
    assert landing is not None
    before = landing.based.tip if landing.based else TIP
    based = replace(BASED, tip=tip, base=base, before=before, carried=carried, at=when)
    return replace(record, landing=replace(landing, based=based))


def checked(record: Record, when: datetime) -> Record:
    """The record with its checks passed at `when` on the tip and the base its branch is on."""
    landing = record.landing
    assert landing is not None
    assert landing.based is not None
    based = landing.based
    run = replace(CHECKED, tip=based.tip, base=based.base, at=when)
    return replace(record, landing=replace(landing, checked=run))


def stopped(record: Record, line: str, head: str, when: datetime) -> Record:
    """The record with the stop line `line` of the server's run for the head `head` at `when`."""
    entry = StateNoted(at=when, status=record.task.status, line=line, head=head)
    return replace(record, journal=(*record.journal, entry))


def proposed_again(record: Record, when: datetime, approval: datetime) -> Record:
    """The record open again, the tip its branch is on proposed at `when` on that base, and the
    owner's approval since `approval` carried to that tip with its moment kept, as
    `merge_approval.moved` carries it over a repair that a review covers."""
    landing = record.landing
    assert landing is not None
    assert landing.based is not None
    tip = landing.based.tip
    proposed = replace(PROPOSED, tip=tip, base=landing.based.base, at=when)
    opened_again = replace(landing, phase="open", proposed=proposed, pushed=tip)
    back = named(replace(record, landing=opened_again), record.task.slug)
    return approved(back, approval)


def authorized(record: Record) -> Record:
    """The record with the digest of its criteria with their tests kept in the owner's approval,
    as an approval keeps it from this change on; an approval of the release before has none."""
    landing = record.landing
    assert landing is not None
    assert landing.standing is not None
    digest = green_proof.criteria_digest(record.task)
    standing = replace(landing.standing, criteria_digest=digest)
    return replace(record, landing=replace(landing, standing=standing))


def front_look(record: Record, *, base: str = MOVED, tree: str = MOVED_TREE) -> Look:
    """The board's look at the task of `record`, which holds the front of the merge line, with
    origin's base at `base` (moved since the checks by default)."""
    basis = MergeBasis(tree=tree, base=base, land="agent", front=record.task.slug)
    return Look(record=record, basis=basis)
