"""The review's stop and the front of the merge line (`model/landing/merge_front.py`): an
approved task that the review's stop holds, with no hold after an update, holds no front, so the
next approval merges."""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.criteria import contract
from lem.model.landing import merge, merge_call, merge_front, merge_texts
from lem.records.landing.propose import Standing
from lem.records.landing.review import Counts
from unit.landing.merges import BY_OWNER, MOVED, MOVED_TREE, moved, opened
from unit.landing.worlds import BASED, CHECKED, MOMENT, READ, REVIEWED

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.records.record import Record

# The merge agent's read of a request on origin's base at `MOVED`.
READ_MOVED = replace(READ, base=MOVED, base_tree=MOVED_TREE)


def named(record: Record, slug: str, status: str = "open") -> Record:
    """The record as the task `slug` in `status`."""
    return replace(record, task=replace(record.task, slug=slug, status=status))


def approved(found: Record, at: datetime = MOMENT) -> Record:
    """The record with the owner's approval standing for its proposed tip since `at`, with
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


def task_c() -> Record:
    """`task-c`, open, its checks passed on `MOVED`, with the merge agent's read of it there."""
    record = opened(checked=replace(CHECKED, base=MOVED), reads=(READ_MOVED,))
    return named(record, "task-c")


def rechecking(**landing: object) -> Record:
    """`task-a` in its recheck on `MOVED`: landing, preparing, its branch on `MOVED`."""
    fields = {
        "phase": "preparing",
        "based": replace(BASED, base=MOVED),
        "checked": replace(CHECKED, base=MOVED),
        **landing,
    }
    return approved(named(opened(**fields), "task-a", "landing"))


def rechecked(**landing: object) -> Record:
    """`task-a`, open again after its recheck passed on `MOVED`: the server merges it next."""
    found = rechecking(**landing)
    landing_now = found.landing
    assert landing_now is not None
    opened_again = replace(landing_now, phase="open")
    return named(replace(found, landing=opened_again), "task-a")


def merges(record: Record, holder: str | None) -> Refusal | merge_call.Merging:
    """The owner's merge of `task-c` on origin's base at `MOVED`, with `holder` at the front."""
    return merge.decide(record, moved(front=holder), BY_OWNER, MOVED_TREE)


def test_an_approval_the_reviews_stop_waits_on_with_no_hold_leaves_the_front() -> None:
    """After an update, an approved open request whose three rounds in a row each left a
    must-fix (11, 9, 2) has the review's stop and no hold: it holds no front, and the next
    approval merges."""
    rounds = tuple(
        replace(
            REVIEWED,
            attempt=number,
            counts=Counts(must_fix=must_fix),
            at=MOMENT + timedelta(minutes=number),
        )
        for number, must_fix in ((1, 11), (2, 9), (3, 2))
    )
    out = rechecked(archived=rounds)
    assert out.task.hold is None
    assert not merge_front.holds(out)
    assert merge_front.front((out, task_c()), land="agent") == "task-c"
    assert isinstance(
        merges(task_c(), merge_front.front((out,), land="agent")), merge_call.Merging
    )
    two = rechecked(archived=rounds[:2])
    assert merge_front.front((two, task_c()), land="agent") == "task-a"
