"""The case of `docs/plans/2026-12-10-stop-merge-answer-merges-once.md`: export-notes-in-order,
the task of PR 242 run autonomous, with decision 3 of the dialectic, stopped at round 3 by the
write of that round, and the steps after it: the owner's answer "merge with the findings filed",
the proposal with the approval it grants, the merge agent's read, and his word that he reviews
the task.

It imports nothing that the change of that plan added, so that a test of a criterion that uses
it fails on the base by what the base does, not by an import.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import review_changes
from lem.model.decisions import log, marks
from lem.model.landing import careful, propose, stop_grant
from lem.model.landing import stop_answer as answer_rule
from lem.records.decisions import Taken
from lem.records.landing.propose import MergeRead
from lem.records.landing.record import Landing
from lem.records.landing.review import Filed
from unit.landing.test_review_stop import at, pr_242
from unit.landing.test_stop_merge import (
    AFTER,
    ANSWERED,
    GREEN_ITEM,
    ITEMS,
    PICTURES_ITEM,
    TIP,
    stopped,
)
from unit.landing.worlds import BASE, CHECKED, TREE, world

if TYPE_CHECKING:
    from lem.model.landing.merge_said import Verdict
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.record import Record

# Decision 3 of export-notes-in-order, which the dialectic took without the owner.
ORDER = Taken(
    id=3,
    at=at(2),
    what="the order of the notes",
    chose="keep the notes in the order of their dates",
    why="the dates are the order a reader expects",
    by="dialectic",
)
# A decision that came after his answer.
LATER = Taken(
    id=4,
    at=at(12),
    what="the name of the export",
    chose="notes.md",
    why="one file a reader opens",
    by="dialectic",
)
NO_EDITS = careful.Edits()
# The words of the three reasons of the stop of round 3, as the proposal gives them.
MUST_FIX = "the review left 2 must-fix"
UNAPPROVED = (
    "the owner did not approve the criteria: they were approved on "
    f"{at(0).date().isoformat()} while the task ran without the owner"
)
DECIDED = (
    'decision 3 was taken without the owner (the order of the notes): "keep the notes in '
    'the order of their dates", by the dialectic'
)
# The two reasons but the must-fix, as the stop's question shows them in the Inbox and in the
# session's line.
SHOWN = (
    UNAPPROVED,
    "decision 3, taken by the dialectic: keep the notes in the order of their dates",
)


def alone(record: Record, *decisions: Taken) -> Record:
    """The task of `record` run autonomous: opened with `--auto`, its criteria approved
    without the owner, and `decisions` on record."""
    task = record.task
    approvals = tuple(replace(one, by="alone") for one in task.criteria.approvals)
    return replace(
        record,
        task=replace(
            task,
            autonomous=True,
            mode="alone",
            criteria=replace(task.criteria, approvals=approvals),
            decisions=(*task.decisions, *decisions),
        ),
    )


def recorded(before: Record, tip: str) -> Record:
    """The record after the write of round 3, which read `tip` and stops the task."""
    third = (stopped(tip).landing or Landing()).reviews[-1]
    return review_changes.recorded(
        before, review=third, world=world(tip=tip), edits=NO_EDITS
    )


def stopped_alone(tip: str = TIP) -> Record:
    """The autonomous task of PR 242 with decision 3 of the dialectic, stopped at round 3
    by the write of that round, which read `tip`."""
    before = pr_242(reviews=(), checked=replace(CHECKED, tip=tip))
    return recorded(alone(before, ORDER), tip)


def answered(record: Record, now: Moment = ANSWERED) -> Record:
    """The record after the owner's merge answer to round 3 at `now`, with the items of the
    round at `AFTER` over the reviewed `TIP`, as `lem land answer` records them."""
    landing = record.landing or Landing()
    places = (
        Filed(finding="m3.1", disposition="item", path=GREEN_ITEM, worth="later"),
        Filed(finding="m3.2", disposition="item", path=PICTURES_ITEM, worth="later"),
    )
    checked = replace(CHECKED, tip=TIP, items_after=ITEMS)
    record = replace(record, landing=replace(landing, filed=places, checked=checked))
    return answer_rule.merged(record, 3, now, AFTER)


def opened(record: Record, now: World) -> Record:
    """The record after `propose`, with his approval that the answer grants, when any."""
    proposed = propose.made(record, now, ())
    standing = stop_grant.granted(record, now, proposed)
    landing = record.landing or Landing()
    return replace(
        record,
        task=replace(record.task, status="open"),
        landing=replace(landing, phase="open", proposed=proposed, standing=standing),
    )


def merge_read(record: Record, verdict: Verdict, minute: int = 20) -> Record:
    """The record with the merge agent's read of the proposed tip on origin's base at minute
    `minute`, whose verdict is `verdict`."""
    landing = record.landing or Landing()
    proposed = landing.proposed
    assert proposed is not None
    read = MergeRead(
        tip=proposed.tip,
        base=BASE,
        base_tree=TREE,
        verdict=verdict,
        why=f"Verdict: {verdict}.",
        at=at(minute),
    )
    return replace(record, landing=replace(landing, reads=(*landing.reads, read)))


def his_word(record: Record, now: Moment) -> Record:
    """The record with the owner's word that he reviews the task, logged at `now`."""
    asked = log.Logged(
        what=marks.REVIEW, chose=marks.REVIEWER, why="I review this one", by="owner"
    )
    return log.logged(record, asked=asked, now=now)
