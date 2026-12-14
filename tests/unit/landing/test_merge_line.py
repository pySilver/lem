"""The merge line (`model/landing/merge_front.py`): of the tasks whose approval, or the merge
agent's read that says merge, waits in the line, one in its recheck on the moved base holds the
front while the run goes on, and then the oldest approval; a red run or a stopped run gives the
front to the next approval; while a task holds the front, every other merge is refused with
`front`, and an approved task behind it starts no run of its own."""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.landing import merge, merge_call, merge_front, merge_texts, phases
from lem.records.journal.landing import CheckEnd
from lem.records.landing.propose import Standing
from lem.records.work import Span
from unit.landing.merges import BY_MERGER, BY_OWNER, MOVED, MOVED_TREE, moved, opened
from unit.landing.worlds import BASED, CHECKED, MOMENT, READ

if TYPE_CHECKING:
    from lem.model.landing.merge_asked import Asked
    from lem.model.landing.world import Due
    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=5)


def named(record: Record, slug: str, status: str = "open") -> Record:
    """The record as the task `slug` in `status`."""
    return replace(record, task=replace(record.task, slug=slug, status=status))


def approved(found: Record, at: datetime = MOMENT) -> Record:
    """The record with the owner's approval standing for its proposed tip since `at`, over
    the reasons and criteria it has now."""
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
    )
    standing = Standing(
        tip=landing.proposed.tip, reasons_digest=digest, by_act="board", at=at
    )
    return replace(found, landing=replace(landing, standing=standing))


def waiting(slug: str, at: datetime) -> Record:
    """The open task `slug`, its checks passed on origin's base before the move, approved at
    `at`, with no read of the merge agent, whose "merge" would put it in the line by the
    moment of that read too."""
    return approved(named(opened(reads=()), slug), at)


def rechecking(
    slug: str = "task-z", at: datetime = MOMENT, **landing: object
) -> Record:
    """The task `slug` in its recheck on `MOVED`, its branch rebased there and its checks of
    `landing` (passed there by default), approved at `at` over those checks."""
    fields = {
        "phase": "preparing",
        "based": replace(BASED, base=MOVED),
        "checked": replace(CHECKED, base=MOVED),
        **landing,
    }
    return approved(named(opened(**fields), slug, "landing"), at)


def stopped(record: Record) -> Record:
    """The record with the newest run of its round stopped at `LATER`."""
    end = CheckEnd(at=LATER, outcome="stopped", say="the checks were stopped")
    return replace(record, journal=(*record.journal, end))


def ran_again(record: Record) -> Record:
    """The record with a run of the checks begun a minute after its stop."""
    span = Span(name="checks", start=LATER + timedelta(minutes=1))
    return replace(record, task=replace(record.task, spans=(*record.task.spans, span)))


RED = replace(CHECKED, base=MOVED, outcome="red")
# Each line of approved tasks, and the task at its front. task-a's approval is the newer one,
# so that a line ordered by the slug alone puts the wrong task first; in the first row the
# recheck's approval is the newer one too, so that only its run puts it at the front.
FRONTS: dict[str, tuple[tuple[Record, ...], str | None]] = {
    "a recheck holds the front before an older approval": (
        (waiting("task-z", MOMENT), rechecking("task-a", LATER)),
        "task-a",
    ),
    "the oldest approval comes next": (
        (waiting("task-a", LATER), waiting("task-z", MOMENT)),
        "task-z",
    ),
    "the front merged, the next approval holds it": (
        (
            named(waiting("task-z", MOMENT), "task-z", "landed"),
            waiting("task-a", LATER),
        ),
        "task-a",
    ),
    "the recheck runs": ((rechecking(), waiting("task-a", LATER)), "task-z"),
    "a red recheck gives the front up": (
        (rechecking(checked=RED), waiting("task-a", LATER)),
        "task-a",
    ),
    "a stopped recheck gives the front up": (
        (stopped(rechecking()), waiting("task-a", LATER)),
        "task-a",
    ),
    "a run begun after the stop holds it again": (
        (ran_again(stopped(rechecking())), waiting("task-a", LATER)),
        "task-z",
    ),
    # `opened` gives the merge agent's read saying merge, which holds the front by itself
    # (criterion 2): with no read and no approval, nothing waits in the line
    "no approval and no read that says merge": (
        (named(opened(reads=()), "task-z"),),
        None,
    ),
}


@pytest.mark.parametrize("row", FRONTS)
def test_merge_line_the_task_at_the_front(row: str) -> None:
    records, front = FRONTS[row]
    assert merge_front.front(records, land="agent") == front


def ready() -> Record:
    """`task-c`, open and green, its checks passed on `MOVED` and the merge agent's read of it
    there saying merge: nothing but the line stops its merge."""
    read = replace(READ, base=MOVED, base_tree=MOVED_TREE)
    record = opened(checked=replace(CHECKED, base=MOVED), reads=(read,))
    return named(record, "task-c")


# Each merge of task-c, the task at the front, and whether the refusal's why, which names the
# task at the front, names task-c too, to say that the owner's approval of it stands; None: it
# merges.
OTHERS: dict[str, tuple[Asked, str | None, bool | None]] = {
    "the merge agent's merge behind the front": (BY_MERGER, "task-z", False),
    "his own word behind the front": (BY_OWNER, "task-z", True),
    "the merge agent's merge at the front": (BY_MERGER, "task-c", None),
    "the merge agent's merge with no front": (BY_MERGER, None, None),
}


@pytest.mark.parametrize("row", OTHERS)
def test_merge_line_every_other_merge_waits_for_the_front(row: str) -> None:
    asked, holder, stands = OTHERS[row]
    found = merge.decide(ready(), moved(front=holder), asked, MOVED_TREE)
    if stands is None:
        assert isinstance(found, merge_call.Merging), found
        return
    assert isinstance(found, Refusal), found
    assert holder is not None
    named = (holder in found.why, "task-c" in found.why)
    assert (found.code, named) == ("front", (True, stands))


# The task at the front, and the due step of an approved task on the moved base; None: it
# waits, on the step `wait`, whose why names the task at the front.
BEHIND: dict[str, tuple[str | None, Due | None]] = {
    "behind another task": ("task-z", None),
    "at the front": ("task-a", merge_front.RESUMES),
    "with no front": (None, merge_front.RESUMES),
}


@pytest.mark.parametrize("row", BEHIND)
def test_merge_line_an_approval_behind_the_front_starts_no_run(row: str) -> None:
    holder, due = BEHIND[row]
    found = phases.due(waiting("task-a", LATER), moved(front=holder))
    if due is not None:
        assert found == due
        return
    assert holder is not None
    assert (found.step, holder in found.why) == ("wait", True)
