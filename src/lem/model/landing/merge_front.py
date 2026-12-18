"""The front of the merge line, read from the task records at each look. A run on the moved base
ranks first, then the earliest standing approval or merge clearance (`front_authority.py`,
`order.decide`). A hold, a review stop, a queued merge or a stopped run can give up the front
without losing that moment. A conflict, a changed tree or a red recheck keeps the task out until
another proposal (`front_stop.out`).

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
    """Resume the front's approved or cleared task through its steps on the moved base. Name the
    authority in its reason. Wait behind another holder (`order.held_back`) so only one run
    takes the front.
    """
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
