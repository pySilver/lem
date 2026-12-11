"""What started an open task's new round, past GitHub's conflict and the owner's careful word,
which `begin.line_of` names first: the line of the round's move to `landing`.

The causes come in the order of the approved chart
(`docs/plans/2026-12-07-new-round-line-names-its-cause.md`, "How it works"): a new commit on the
tip, the one the gap's builder made while its span is open or any other; a run of the checks that
holds no more on the same tip, its criteria's tests before its definitions, though `checks.holds`
tests the definitions first; a later run of the criteria's tests that waits for the short read of
what it printed (`review.renewal`); and last a base that moved. Each is read from the record and
the world the start gathered, and no key is added to a record for it.
"""

from typing import TYPE_CHECKING

from lem.model.landing import checks, merge_gap, review
from lem.model.landing.world import Due
from lem.model.task import spans

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.record import Landing
    from lem.records.record import Record

AGAIN = ": the checks run again"
NO_PROPOSAL = f"no proposal is on record{AGAIN}"
GAP = f"the builder closed the gap the merge agent named with a new commit{AGAIN}"
COMMIT = f"the branch has a new commit since the checks last ran{AGAIN}"
CRITERIA = f"the tests of the criteria changed since the checks ran{AGAIN}"
DEFINITIONS = f"the check definitions changed since the checks ran{AGAIN}"
MOVED = f"the base moved{AGAIN}"


def cause_of(record: Record, landing: Landing, world: World) -> str:
    """The line of the new round of the open task's `landing` in `world`: a new commit on the
    tip, a run of the checks that holds no more on the same tip, a later run that waits for its
    short read, else a base that moved; with no proposal on record, neither a new commit nor a
    moved base is known."""
    proposed = landing.proposed
    if proposed is None:
        return NO_PROPOSAL
    if world.tip != proposed.tip:
        if gap_closed(record, landing):
            return GAP
        return COMMIT
    due = checks.holds(record, world)
    if isinstance(due, Due):
        return checks_line(record, landing, world, due)
    return review.LATER_RUN if review.renewal(record, world) else MOVED


def gap_closed(record: Record, landing: Landing) -> bool:
    """Whether the new commit is the close of the gap the merge agent named: the task's gap
    round was made on the proposed tip, and the span of its builder is still open, so the
    worktree whose HEAD is the tip is that builder's (`merge_gap.closing`; the session starts
    the round before it ends the span)."""
    made, proposed = landing.gap_round, landing.proposed
    if made is None or proposed is None or made.tip != proposed.tip:
        return False
    builder = spans.open_at(record.task.spans, "builder", merge_gap.BUILDER)
    return builder is not None


def checks_line(record: Record, landing: Landing, world: World, due: Due) -> str:
    """The line of a run of the checks that holds no more on the same tip, `due` the step
    `checks.holds` gave: the criteria's tests first, then the check definitions, in the
    approved chart's order (`checks.holds` tests the definitions first); else its why."""
    checked = landing.checked
    if checked is None:
        return f"{due.why}{AGAIN}"
    if checked.criteria_digest != record.task.criteria.digest:
        return CRITERIA
    plan = record.task.plan
    plan_path = plan.path if plan else None
    if checked.inputs != checks.inputs(world.rules, plan_path):
        return DEFINITIONS
    return f"{due.why}{AGAIN}"
