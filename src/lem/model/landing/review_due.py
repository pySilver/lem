"""Which review a change gets (`land.due_of` on `main`): its floor, the rounds and the silent
attempts so far, and the read of a builder's resolution of a conflict.

The floor is what no judgment goes under: the full set for a careful request, a round for a
large plan, after a review that found a must-fix or after the owner's repair at the merge call,
else one read. Which profiles fit a change is read from the diff and from what each profile is
for, by an agent: no code decides that.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.model.landing import carry, owner_repair, review_run, scope_end
from lem.model.landing.review_said import Kind
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.review import Reviewed
    from lem.records.landing.start import Resolution
    from lem.records.record import Record

# A plan of more tasks than this is large: it gets a round at the least. An unmeasured estimate.
LARGE_AFTER = 3
# The rounds of review a change gets; what the last of them leaves open goes to the owner
# (`stages/land.md`, step 5), but a must-fix of the second gets its fix and a third round
# (`used`). Three rounds in a row with a must-fix stop the task (`review_run.STOP_AT`).
ROUNDS = 2
# A review that no source answered is started once more; after this many in a row the request
# goes on to the owner as not reviewed (`stages/land.md`, step 5).
SILENT_REVIEWS = 2
# The rounds as the reason the request goes on says them.
SPELLED = MappingProxyType({2: "two", 3: "three"})
# Why the request goes on when the fix builder of its newest round ended it as out of scope.
OUT_OF_SCOPE = "the fix of round {0} needs the owner ({1})"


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


def since(landing: Landing, stop: Moment | None = None) -> Moment | None:
    """Count round and silence limits anew after the latest gap round, repair answer or merge
    repair that did not end without a commit, or front stop for a changed tree or red run. Each
    needs its own review even after two rounds. None without such a mark.
    """
    gap = landing.gap_round
    marks = [
        answer.at
        for answer in landing.answers
        if answer.answer == "repair" and answer.ended is None
    ]
    marks.extend(owner_repair.marks(landing))
    if gap is not None:
        marks.append(gap.at)
    if stop is not None:
        marks.append(stop)
    return max(marks) if marks else None


def counted(landing: Landing, stop: Moment | None = None) -> tuple[Reviewed, ...]:
    """The rounds that the limit of `ROUNDS` counts: those after the mark of `since`."""
    mark = since(landing, stop)
    if mark is None:
        return rounds(landing)
    return tuple(one for one in rounds(landing) if one.at > mark)


def used(landing: Landing, stop: Moment | None = None) -> str | None:
    """Why the rounds after the mark of `since` are used, so that the request goes on: its
    newest round's fix builder ended it as out of scope, or `ROUNDS` rounds read it and the
    newest is not a second round that left a must-fix, which gets its fix and a third. None
    while another round is due."""
    found = counted(landing, stop)
    if not found:
        return None
    newest = found[-1]
    end = scope_end.of(landing, newest) if newest.counts.must_fix else None
    if end is not None:
        return OUT_OF_SCOPE.format(end.round, end.why)
    third = len(found) == ROUNDS and newest.counts.must_fix
    if len(found) < ROUNDS or third:
        return None
    return f"{SPELLED.get(len(found), str(len(found)))} rounds reviewed it"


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
    """How many attempts in a row, the newest last, no source answered, after the mark of
    `since` (with `stop`, the moment of the newest stop of the server's run of the front for a
    changed tree or a red run, `front_stop.since`)."""
    mark = since(landing, stop)
    count = 0
    for review in reversed(landing.reviews):
        if review.answered or (mark is not None and review.at <= mark):
            break
        count += 1
    return count


def resolution_due(landing: Landing, world: World) -> Resolution | None:
    """Read just an unread resolution or rebuild at this tip when the review covered the tip
    before, judged the bar and left no must-fix. Otherwise review the change as a whole since a
    resolution read needs the earlier list of lowered bars.
    """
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


def repaired(landing: Landing) -> bool:
    """Whether the owner's newest repair at the merge call that did not end with no commit has
    no answered round of the change after it yet: the round of his repair is due."""
    found = owner_repair.newest_open(landing)
    if found is None:
        return False
    return all(one.at <= found.at for one in rounds(landing))


def round_after(landing: Landing, accepted: Reviewed | None) -> str | None:
    """Why the change gets a round at the least after an earlier review: a must-fix of an
    answered review but `accepted`, the owner's newest "repair once more" at the review's stop
    (`review_run.repairing`), or his repair at the merge call (`repaired`); None otherwise."""
    answered = (
        review for review in landing.reviews if review.answered and review != accepted
    )
    if any(review.counts.must_fix for review in answered) or review_run.repairing(
        landing
    ):
        return "an earlier review found a must-fix: after its fix a round reviews the change"
    if repaired(landing):
        return (
            "the owner answered the merge call with Repair: a round reviews his repair"
        )
    return None


def floor(
    record: Record,
    careful: tuple[str, ...],
    *,
    resolution: bool = False,
    accepted: Reviewed | None = None,
) -> Floor:
    """The least review the change gets now, and why. A review whose findings the owner
    chose to file cannot raise its own floor. A new review after Repair gets a round,
    also when the stopped review is in the archive, and so does the review of the owner's
    repair at the merge call (`repaired`)."""
    if resolution:
        kind: Literal["read", "full"] = "full" if careful else "read"
        return Floor(kind=kind, why="a builder resolved a conflict with the base")
    if careful:
        return Floor(kind="full", why=f"the request is careful: {careful[0]}")
    plan = record.task.plan
    tasks = None if plan is None else plan.tasks
    if tasks is not None and tasks > LARGE_AFTER:
        return Floor(kind="round", why=f"the plan has {tasks} tasks, more than three")
    after = round_after(record.landing or Landing(), accepted)
    if after is not None:
        return Floor(kind="round", why=after)
    return Floor(
        kind="read",
        why="nothing asks for more than one read: the diff and what each profile is for decide",
    )
