"""Which review a change gets (`land.due_of` on `main`): its floor, the rounds and the silent
attempts so far, and the read of a builder's resolution of a conflict.

The floor is what no judgment goes under: the full set for a careful request, a round for a
large plan or after a review that found a must-fix, else one read. Which profiles fit a change
is read from the diff and from what each profile is for, by an agent: no code decides that.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.model.landing import carry, review_run
from lem.model.landing.review_said import Kind
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.review import Reviewed
    from lem.records.landing.start import Resolution
    from lem.records.record import Record

# A plan of more tasks than this is large: it gets a round at the least. The three-touches
# plan's own line (2026-11-15), not a measurement.
LARGE_AFTER = 3
# The rounds of review a change gets; what the last of them leaves open goes to the owner
# (`stages/land.md`, step 5).
ROUNDS = 2
# A review that no source answered is started once more; after this many in a row the request
# goes on to the owner as not reviewed (`stages/land.md`, step 5).
SILENT_REVIEWS = 2


class Floor(Frozen, frozen=True, kw_only=True):
    """The least review the change gets, and why."""

    kind: Kind
    why: str


class Facts(Frozen, frozen=True, kw_only=True):
    """What `read --record` reads besides the record and the world: each reason the request
    is careful, the backlog folder, its files at the base, the items other open tasks'
    branches add, each keyed `SLUG:PATH`."""

    careful: tuple[str, ...] = ()
    folder: str = "docs/backlog"
    at_base: frozenset[str] = frozenset()
    elsewhere: frozenset[str] = frozenset()


def rounds(landing: Landing) -> tuple[Reviewed, ...]:
    """The answered reviews of the change; the read of a resolution is no round."""
    return tuple(
        review
        for review in landing.reviews
        if review.answered and review.of == "change"
    )


def counted(landing: Landing, stop: Moment | None = None) -> tuple[Reviewed, ...]:
    """The rounds that the limit of `ROUNDS` counts: those after the task's gap round, so
    that the fix of a gap the merge agent named gets a review of its own
    (`model/landing/merge_gap.py`), those after the owner's newest "repair once more" at
    the stop after review rounds that keep leaving a must-fix, so that the fix he asked for
    gets one more round (`model/landing/stop_answer.py`), and those after the newest stop of
    the server's run of the front for a changed tree or a red run (`stop`, the moment of its
    line in the task's journal, `front_stop.since`), so that the changed change gets a review
    of its own also after two rounds."""
    gap = landing.gap_round
    marks = [answer.at for answer in landing.answers if answer.answer == "repair"]
    if gap is not None:
        marks.append(gap.at)
    if stop is not None:
        marks.append(stop)
    if not marks:
        return rounds(landing)
    since = max(marks)
    return tuple(one for one in rounds(landing) if one.at > since)


def after_merge(landing: Landing) -> Landing:
    """The attempts that count toward the limit when Merge left a new review due.

    For example, a builder's commit after a hook refusal needs its own review.
    """
    if not landing.answers or landing.answers[-1].answer != "merge":
        return landing
    since = landing.answers[-1].at
    return replace(
        landing, reviews=tuple(one for one in landing.reviews if one.at > since)
    )


def silent_run(landing: Landing, stop: Moment | None = None) -> int:
    """How many attempts in a row, the newest last, no source answered; with `stop`, the
    moment of the newest stop of the server's run of the front for a changed tree or a red run
    (`front_stop.since`), only the attempts after it."""
    count = 0
    for review in reversed(landing.reviews):
        if review.answered or (stop is not None and review.at <= stop):
            break
        count += 1
    return count


def resolution_due(landing: Landing, world: World) -> Resolution | None:
    """A builder's resolution of a conflict, or Lem's rebuild of its built files, whose one
    read is due: made on this very tip, not read yet, after the newest answered review read
    the tip before the rebase, or covered it at its proposal (a clean rebase carried it there,
    `carry.covers_before`), left no must-fix and judged the bar (`land.cmd_base` and
    `land.due_of` on `main`). A commit after it, a must-fix the review left, or a review of the
    release before, which did not judge the bar (`model/landing/bar.py`), makes the change one
    the rules of a change review whole: a read of the resolution alone carries the list of the
    lowered bars of a review that made one."""
    found = landing.resolution
    if found is None or found.read is not None or found.after != world.tip:
        return None
    answered = [review for review in landing.reviews if review.answered]
    if not answered:
        return None
    last = answered[-1]
    carried = last == carry.newest(landing) and carry.covers_before(
        landing, found.before
    )
    if last.tip != found.before and not carried:
        return None
    if last.counts.must_fix or not last.bar_listed:
        return None
    return found


def floor(
    record: Record,
    careful: tuple[str, ...],
    *,
    resolution: bool = False,
    accepted: Reviewed | None = None,
) -> Floor:
    """The least review the change gets now, and why. A review whose findings the owner
    chose to file cannot raise its own floor. A new review after Repair gets a round,
    also when the stopped review is in the archive."""
    if resolution:
        kind: Literal["read", "full"] = "full" if careful else "read"
        return Floor(kind=kind, why="a builder resolved a conflict with the base")
    if careful:
        return Floor(kind="full", why=f"the request is careful: {careful[0]}")
    plan = record.task.plan
    tasks = None if plan is None else plan.tasks
    if tasks is not None and tasks > LARGE_AFTER:
        return Floor(kind="round", why=f"the plan has {tasks} tasks, more than three")
    landing = record.landing or Landing()
    answered = (
        review for review in landing.reviews if review.answered and review != accepted
    )
    if any(review.counts.must_fix for review in answered) or review_run.repairing(
        landing
    ):
        return Floor(
            kind="round",
            why="an earlier review found a must-fix: after its fix a round reviews the change",
        )
    return Floor(
        kind="read",
        why="nothing asks for more than one read: the diff and what each profile is for decide",
    )
