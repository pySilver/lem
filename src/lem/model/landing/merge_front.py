"""The front of the merge line (the owner's ruling of 2026-11-25 on his approval through a moved
base, his addition of 2026-11-30, and his ruling F2 of 2026-12-12): the task whose authority
comes first in the line, read from the task records at each look, with no record of its own.

A task's authority is the owner's approval that stands, or the merge agent's read of the
proposed tip that says merge, for a request the merge agent may merge (`front_authority.py`,
which keeps the two apart: the read is never his approval). Who lands (`branch.land`) is the
settings' word, which each reader gives as it read it (`land`).

A task waits in the line (`waits`, which the board's count of the line reads too) while it is
open or landing, no merge call of it is on record, no red run of its recheck keeps it out until
its builder's fix is proposed (`merge_recheck.repair`), no stop line of the server's run of the
front keeps it out until a proposal after it (a conflict, a changed tree, a red run:
`front_stop.out`), its newest run is not red, and its authority holds (`front_authority.of`:
the owner's approval by the one rule, `merge_approval.stands`, which a refusal of its proposed
tip but Lem's own for a moved base ends; while its recheck runs, stopped or not, the proposal's
reasons stand in). It holds the front (`holds`) while, beside that, no hold stops the task (a
park, a block, a breaker, a question to the owner), the review's stop does not wait for the
owner's answer (`review_run.stop`, also with no hold on the task, as after an update), GitHub
does not hold its merge in its queue, and the newest run of its round did not end stopped with
no run begun after it: a stopped run keeps the task's place in the line by the moment of its
authority, and gives the front to the next one until a run begins again.
Of the tasks that hold it, one in its run on the moved base comes first
(`merge_recheck.rechecks`): a task in its `landing`, or open after the round that its authority
began on a moved base ended green, so that the run keeps the front until the task merges or
leaves the line; the oldest first authority comes next. The order rule ranks them
(`order.decide`, which `front` asks), and tells whether a task waits behind the one at the front.
A task whose conflict a builder repairs gives up the front, and comes back before each task
approved after it, once the task in its run at that moment is done.

While a task holds the front, no other task merges through Lem (`front_refusal.refusal`), and a
task behind it starts no run of its own (`resumes`): the runs on a moved base go one at a time,
in the order of the authorities, and an older one back from its builder's fix waits for the run
that holds the front. The owner's own word for a task behind the front, refused for it, is kept
as his approval that stands (`front_kept.py`), so the task joins the line by the moment of his
word and merges after the front with no second approval. A task that falls out of the front
waits for the owner, for GitHub or for a builder, and the next one holds it at once.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    front_authority,
    front_refusal,
    front_stop,
    merge_recheck,
    order,
    review_run,
)
from lem.model.landing.world import Due
from lem.records.journal.landing import CheckEnd

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.model.landing.world import World
    from lem.records.base import Slug
    from lem.records.record import Record

# The statuses in which an authority waits in the line: open, or landing in its recheck.
LINED = frozenset(("open", "landing"))
CODE = front_refusal.CODE
# The step due at the front on a moved base, with a why that names the authority that holds the
# task: the owner's approval (`RESUMES`, whose words the session's prompt matches), or the merge
# agent's read that says merge, which is never his approval (`RESUMES_READ`).
RESUMES = Due(step="start", why="the approval stands: rebase and run the checks again")
RESUMES_READ = Due(
    step="start",
    why="the merge agent's read that says merge holds the line: rebase and run the checks "
    "again",
)
# The stop lines of the server's run of the front (`front_stop.py`), which its run writes.
STOP_CONFLICT = front_stop.CONFLICT
STOP_TREE = front_stop.TREE
STOP_RED = front_stop.RED
STOP_STEP = front_stop.STEP


def waits(record: Record, *, land: front_authority.Land = None) -> bool:
    """A task's authority waits through the base work, unless the checks refuse it or a stop
    line of the server's run keeps it out; whether it holds, a refusal of its tip but Lem's own
    for a moved base too, is the one rule's (`front_authority.of`)."""
    return authority(record, land) is not None


def authority(
    record: Record, land: front_authority.Land
) -> front_authority.Authority | None:
    """The authority that holds this task's place in the line while it waits there; None for
    a task out of the line."""
    landing = record.landing
    if landing is None or record.task.status not in LINED:
        return None
    if landing.intent is not None:
        return None
    checked = landing.checked
    if merge_recheck.repair(landing) or (checked and checked.outcome == "red"):
        return None
    if front_stop.out(record) is not None:
        return None
    return front_authority.of(record, land)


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


def holds(record: Record, *, land: front_authority.Land = None) -> bool:
    """Whether this task's authority may hold the front of the merge line: never while a hold
    or the review's stop waits on the task."""
    return approved(record, land) is not None


def front(records: Iterable[Record], *, land: front_authority.Land) -> Slug | None:
    """The task that holds the front of the merge line, as the order rule ranks those whose
    authority may hold it (`order.decide`): one in its run on the moved base
    (`merge_recheck.rechecks`), and then the oldest first authority; None when none may. An
    older authority that comes back from its builder's fix takes the front only when the task
    of that run has merged or left the line."""
    found = (lined(record, land) for record in records)
    placed = tuple(one for one in found if one is not None)
    held = order.decide(order.Facts(lined=placed)).of("front")
    return held[0] if held else None


def lined(record: Record, land: front_authority.Land) -> order.Lined | None:
    """This task's place in the merge line as the order rule takes it: its slug, the moment of
    its first authority and whether it is in its run on the moved base; None for a task whose
    authority may not hold the front."""
    found = approved(record, land)
    if found is None:
        return None
    moved = merge_recheck.rechecks(record, found.since)
    return order.Lined(slug=record.task.slug, at=found.at, moved=moved)


def approved(
    record: Record, land: front_authority.Land
) -> front_authority.Authority | None:
    """The authority of a task that may hold the front, with the moment of its first
    authority, by which it ranks, and the moment its run on the moved base counts from; None
    for any other task. Whether a hold or the review's stop keeps it out is asked first: it is
    cheap, and the authority need not be judged then."""
    landing = record.landing
    if landing is None or record.task.hold is not None:
        return None
    if review_run.stop(landing) is not None or landing.accepted is not None:
        return None
    found = authority(record, land)
    if found is None or stopped(record):
        return None
    return found


def resumes(record: Record, world: World) -> Due | None:
    """A task's authority on a moved base resumes through its landing steps once it holds the
    front of the merge line: the owner's approval that stands by the one rule
    (`merge_approval.stands`), or the merge agent's read of the proposed tip that says merge
    (`front_authority.of`), read with no look, since the review's cover of the change on the
    moved base is judged at the proposal after its round; an approval on record that does not
    stand now leaves the merge to the owner. Its why names that authority (`RESUMES` or
    `RESUMES_READ`). While another task holds the front, which the order rule tells
    (`order.held_back`), the task waits, and its run on the moved base starts when it holds the
    front."""
    landing = record.landing
    if landing is None or not merge_recheck.moved(landing, world.base):
        return None
    found = front_authority.of(record, world.rules.land)
    if found is None:
        return None
    holder = world.front
    if not order.held_back(record.task.slug, holder):
        return RESUMES if found.by == "owner" else RESUMES_READ
    why = (
        f"{holder} holds the front of the merge line: this task's run of the checks on the "
        f"moved base starts when {holder} has merged or left the front"
    )
    return Due(step="wait", why=why)
