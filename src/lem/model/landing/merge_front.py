"""The front of the merge line (the owner's ruling of 2026-11-25 on his approval through a moved
base, and his addition of 2026-11-30): the task whose approval comes first in the line, read
from the task records at each look, with no record of its own.

An approval waits in the line (`waits`, which the board's count of the line reads too) while
the task is open or landing, no merge call of it is on record, no red run of its recheck keeps it
out until its builder's fix is proposed (`merge_recheck.repair`), its newest run is not red, and
the owner's approval stands by the one rule (`merge_approval.stands`, which a refusal of its
proposed tip but Lem's own for a moved base ends; while its recheck runs, stopped or not, the
proposal's reasons stand in). It holds the front (`holds`) while, beside that, no hold stops
the task (a park, a block, a breaker, a question to the owner), the review's stop does not
wait for the owner's answer (`review_run.stop`, also with no hold on the task, as after an
update), GitHub does not hold its merge in its queue, and the newest run of its round did not
end stopped with no run begun after it: a stopped run keeps the task's place in the line by the
moment of the approval, and gives the front to the next approval until a run begins again.
Of the tasks that hold it, one in its run on the moved base comes first
(`merge_recheck.rechecks`): a task in its `landing`, or open after the round that its approval
began on a moved base ended green, so that the run keeps the front until the task merges or
leaves the line; the oldest approval comes next (`front`).

While a task holds the front, no other task merges through Lem (`refusal`), and an approved
task behind it starts no run of its own (`resumes`): the runs on a moved base go one at a time,
in the order of the approvals, and an older approval back from its builder's fix waits for the
run that holds the front. The owner's own word for a task behind the front, refused for
it, is kept as his approval that stands (`front_kept.py`), so the task joins the line by the
moment of his word and merges after the front with no second approval. A task that falls out
of the front waits for the owner, for GitHub or for a builder, and the next one holds it at
once.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import merge_approval, merge_recheck, review_run
from lem.model.landing.world import Due
from lem.records.journal.landing import CheckEnd

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.model.landing.world import World
    from lem.records.base import Moment, Slug
    from lem.records.record import Record

# The statuses in which an approval waits in the line: open, or landing in its recheck.
LINED = frozenset(("open", "landing"))
CODE = "front"
RESUMES = Due(step="start", why="the approval stands: rebase and run the checks again")


def waits(record: Record) -> bool:
    """A standing approval waits through the base work, unless the checks refuse it; whether
    it stands, a refusal of its tip but Lem's own for a moved base too, is the one rule's
    (`merge_approval.stands`)."""
    landing = record.landing
    if landing is None or record.task.status not in LINED:
        return False
    if landing.intent is not None:
        return False
    checked = landing.checked
    if merge_recheck.repair(landing) or (checked and checked.outcome == "red"):
        return False
    return merge_approval.stands(record).standing is not None


def stopped(record: Record) -> bool:
    """Whether the newest run of the checks of this round ended stopped, and no run began
    after it: the stop leaves the earlier run on record, and only the next run's span says
    that the checks run again."""
    landing = record.landing
    began = landing.started.at if landing and landing.started else None
    ends = [
        entry
        for entry in record.journal
        if isinstance(entry, CheckEnd) and (began is None or entry.at >= began)
    ]
    if not ends or ends[-1].outcome != "stopped":
        return False
    at = ends[-1].at
    return not any(
        span.name == "checks" and span.start > at for span in record.task.spans
    )


def holds(record: Record) -> bool:
    """Whether this task's approval may hold the front of the merge line: never while a hold
    or the review's stop waits on the task."""
    landing = record.landing
    if landing is None or record.task.hold is not None:
        return False
    if review_run.stop(landing) is not None:
        return False
    return landing.accepted is None and waits(record) and not stopped(record)


def front(records: Iterable[Record]) -> Slug | None:
    """The task that holds the front of the merge line: of those whose approval may hold it,
    one in its run on the moved base (`merge_recheck.rechecks`), and then the oldest approval;
    None when no approval may. An older approval that comes back from its builder's fix takes
    the front only when the task of that run has merged or left the line."""
    lined = sorted(
        (record for record in records if approved(record) is not None),
        key=lambda record: (
            not merge_recheck.rechecks(record),
            approved(record),
            record.task.slug,
        ),
    )
    return lined[0].task.slug if lined else None


def approved(record: Record) -> Moment | None:
    """The moment of the owner's approval of a task that may hold the front; None for any
    other task. Whether the task may hold the front is asked first: it is cheap, and it is
    false for every task that left the line, whose approval need not be judged."""
    if not holds(record):
        return None
    standing = merge_approval.stands(record).standing
    return standing.at if standing is not None else None


def resumes(record: Record, world: World) -> Due | None:
    """An approval on a moved base resumes through its landing steps once it holds the front
    of the merge line: one that stands by the one rule (`merge_approval.stands`), read with no
    look, since the review's cover of the change on the moved base is judged at the proposal
    after its round; an approval on record that does not stand now leaves the merge to the
    owner. While another task holds the front, the approved task waits, and its run on the
    moved base starts when it holds the front."""
    landing = record.landing
    if landing is None or not merge_recheck.moved(landing, world.base):
        return None
    if merge_approval.stands(record).standing is None:
        return None
    holder = world.front
    if holder is None or holder == record.task.slug:
        return RESUMES
    why = (
        f"{holder} holds the front of the merge line: this task's run of the checks on the "
        f"moved base starts when {holder} has merged or left the front"
    )
    return Due(step="wait", why=why)


def refusal(record: Record, world: World, *, stands: bool = False) -> Refusal | None:
    """Why the merge of this task waits for the task at the front of the merge line; with
    `stands`, the owner's approval of this task stands, and his word needs no repeat."""
    holder = world.front
    slug = record.task.slug
    if holder is None or holder == slug:
        return None
    why = (
        f"{holder} holds the front of the merge line: no other task merges until its run "
        "of the checks on the moved base ends and it merges, or it leaves the front: nothing "
        "was merged"
    )
    if not stands:
        fix = f"the merge goes on when that run ends: lem land merge {slug} then"
        return Refusal(CODE, why, fix)
    return Refusal(
        CODE,
        f"{why}; the owner's approval of {slug} stands, and keeps its place in the merge "
        "line by its moment",
        f"nothing to do: Lem lands {slug} after {holder}, with no second approval",
    )
