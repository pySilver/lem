"""The rule of a live step (`model/retention/needed.py`, `why`): the prune keeps the whole folder
of an ended task past `state.keep_days` while a live step still needs it, and deletes it at the
first run after that need ends (criterion 2 of
`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, task 1).

The rule takes the ended record, every record of the read (the ended one too) and the worktree
git lists for the task, at its path or on its branch (None when it lists none), and gives why a
live step needs the task, naming the task that needs it or the worktree, or None. A live step
needs it in six cases: a part of a feature that has not ended; the task in the `after` of a
task that has not ended, in any status; the repair of a red-base hold, also one a park put
aside; a dropped task in the line of a resumed task that has not ended; the task in the `after`
of a dropped task that its resume still opens from its breaker; and a worktree that git still
lists.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT, record
from lem.model.retention import needed
from lem.model.task import red_base
from lem.records.decisions import Breaker
from lem.records.holds import Blocked, Parked

if TYPE_CHECKING:
    from lem.records.record import Record

# A worktree of the task that git lists at another path than the one Lem made.
ELSEWHERE = "/Users/dev/inspect"


def red(after: str) -> Blocked:
    """The block of a landing that waits for the repair `after` of a red base."""
    return Blocked(why=red_base.WHY, fix="lem task move ...", after=after, since=MOMENT)


# The stop of a build at the breaker, which waits for the owner's help, start again or drop.
STOPPED = Breaker(
    id=1,
    at=MOMENT,
    cause="criteria",
    what="The note has no place that keeps criterion 1",
    document="breaker.md",
    handoff="handoff.md",
)

# Each case: the slug of the ended task, every record of the read, the worktree git lists, and
# the value the reason must carry (the task that needs it, or the worktree), None for no need.
# The feature that builds names no part in its `after`, so that only `part_of` keeps its part.
CASES = [
    pytest.param(
        "part-a",
        (
            record("part-a", status="landed", part_of="big-feat"),
            record("big-feat", status="building"),
        ),
        None,
        "big-feat",
        id="part-of-a-feature-that-builds",
    ),
    pytest.param(
        "part-a",
        (
            record("part-a", status="landed", part_of="big-feat"),
            record("big-feat", status="landed", after=("part-a",)),
        ),
        None,
        None,
        id="part-of-a-feature-that-landed",
    ),
    pytest.param(
        "old-fix",
        (
            record("old-fix", status="landed"),
            record("next-step", status="queued", after=("old-fix",)),
        ),
        None,
        "next-step",
        id="after-of-a-queued-task",
    ),
    pytest.param(
        "old-fix",
        (
            record("old-fix", status="landed"),
            record("next-step", status="building", after=("old-fix",)),
        ),
        None,
        "next-step",
        id="after-of-a-building-task",
    ),
    pytest.param(
        "old-fix",
        (
            record("old-fix", status="landed"),
            record("next-step", status="landed", after=("old-fix",)),
        ),
        None,
        None,
        id="after-of-a-task-that-landed",
    ),
    pytest.param(
        "fix-base",
        (
            record("fix-base", status="landed"),
            record("slow-page", status="ready", hold=red("fix-base")),
        ),
        None,
        "slow-page",
        id="repair-of-a-red-base",
    ),
    pytest.param(
        "fix-base",
        (
            record("fix-base", status="landed"),
            record(
                "slow-page",
                status="ready",
                hold=Parked(since=MOMENT, held=red("fix-base")),
            ),
        ),
        None,
        "slow-page",
        id="repair-of-a-parked-red-base",
    ),
    pytest.param(
        "fix-base",
        (
            record("fix-base", status="landed"),
            record("slow-page", status="landed"),
        ),
        None,
        None,
        id="repair-of-a-red-base-whose-task-landed",
    ),
    pytest.param(
        "gift-note",
        (
            record("gift-note", status="dropped"),
            record("gift-note-2", status="building", resumed_from="gift-note"),
        ),
        None,
        "gift-note-2",
        id="drop-resumed-in-a-task-that-builds",
    ),
    pytest.param(
        "gift-note",
        (
            record("gift-note", status="dropped"),
            record("gift-note-2", status="dropped", resumed_from="gift-note"),
            record("gift-note-3", status="building", resumed_from="gift-note-2"),
        ),
        None,
        "gift-note-3",
        id="drop-at-the-start-of-a-line-that-builds",
    ),
    pytest.param(
        "gift-note",
        (
            record("gift-note", status="dropped"),
            record("gift-note-2", status="landed", resumed_from="gift-note"),
        ),
        None,
        None,
        id="drop-resumed-in-a-task-that-landed",
    ),
    pytest.param(
        "gift-note",
        (record("gift-note", status="dropped"),),
        None,
        None,
        id="drop-nobody-resumed",
    ),
    pytest.param(
        "old-fix",
        (
            record("old-fix", status="landed"),
            record(
                "next-step", status="dropped", after=("old-fix",), decisions=(STOPPED,)
            ),
        ),
        None,
        "next-step",
        id="after-of-a-drop-its-breaker-resumes",
    ),
    pytest.param(
        "old-fix",
        (
            record("old-fix", status="landed"),
            record(
                "next-step", status="dropped", after=("old-fix",), decisions=(STOPPED,)
            ),
            record(
                "next-step-2",
                status="landed",
                after=("old-fix",),
                resumed_from="next-step",
            ),
        ),
        None,
        None,
        id="after-of-a-drop-that-went-on",
    ),
    pytest.param(
        "odd-branch",
        (record("odd-branch", status="landed", branch="fix/odd-branch"),),
        ELSEWHERE,
        ELSEWHERE,
        id="worktree-at-another-path",
    ),
    pytest.param(
        "odd-branch",
        (record("odd-branch", status="landed", branch="fix/odd-branch"),),
        None,
        None,
        id="worktree-gone",
    ),
]


@pytest.mark.parametrize(("slug", "every", "worktree", "carries"), CASES)
def test_criterion_2_a_live_step_keeps_an_ended_task_until_its_need_ends(
    slug: str, every: tuple[Record, ...], worktree: str | None, carries: str | None
) -> None:
    old = next(one for one in every if one.task.slug == slug)

    reason = needed.why(old, every, worktree=worktree)

    if carries is None:
        assert reason is None
        return
    assert reason is not None
    assert carries in reason
