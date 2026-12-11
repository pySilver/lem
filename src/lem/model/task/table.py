"""The table of statuses (the design's part 3): where `lem task move` may take a task, and why
it may not.

The landing's own statuses (`landing`, `open`, `landed`) are entered by `lem land` alone. A
task with its landing takes no lead's state (a lead that woke late), but for `ready` with a
start over, which only the landing's refusal names, `shaping` (the owner's standard track) and
the drop. An ended task stays ended. A parked task leaves its park by a resume or a drop, a
seat's block by the owner's go on (`lem seat again`) or a drop, the block of a record repaired
with a loss by his go on (`lem task repair --confirmed`) or a drop, and the stop after review
rounds that keep leaving a must-fix, with its hold, with none after an update or under another
hold, by the owner's answer or a drop. Each move of `lem task move`, of his word that starts a
queued task and of `lem task build`, the three ways into a build, is written through
`move_write.moved`, the one place that checks the holds and the stop for it, under the record's
lock.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import other_hold, review_run, review_stop
from lem.model.task import queue
from lem.records.base import Frozen
from lem.records.holds import Blocked, Parked

if TYPE_CHECKING:
    from lem.records.record import Record
    from lem.records.task import Status, Task

ENDED = frozenset(("landed", "dropped", "answered"))
LANDING = frozenset(("landing", "open"))
BY_LAND = frozenset(("landing", "open", "landed"))
DROPPED = "dropped"
READY = "ready"
MOVE = "move"
# Where each status may go by `lem task move`, a drop included.
MOVES = MappingProxyType(
    {
        "queued": "shaping building dropped",
        "shaping": "building answered queued dropped",
        "building": "queued planned ready shaping answered dropped",
        "planned": "building dropped",
        "ready": "building shaping dropped",
        "landing": "ready shaping planned dropped",
        "open": "ready dropped",
    }
)


class Moved(Frozen, frozen=True, kw_only=True):
    """A move: the task, the status it left, and the one it is in."""

    slug: str
    was: str
    status: str


WAKE = "a reply or a message about it that comes now is a stale wake-up: nothing is written"


def held_refusal(task: Task, status: Status) -> Refusal | None:
    """Why the task's hold refuses `status`: a park, a seat that failed, a record repaired with
    a loss, or the stop after review rounds that keep leaving a must-fix, which waits for the
    owner's answer."""
    hold, slug = task.hold, task.slug
    if isinstance(hold, Parked) and status != DROPPED:
        return Refusal(
            "parked",
            f"{slug} is parked: the owner put it aside, and {WAKE}",
            f"lem task resume {slug} brings it back on his word; a drop ends it",
        )
    if isinstance(hold, Blocked) and hold.seat and status != DROPPED:
        return Refusal(
            "seat-blocked",
            f"{slug} is blocked: the seat {hold.seat} failed, and only the owner's go on "
            "lifts that block",
            f"lem seat again {slug} on his word; a drop ends it",
        )
    if isinstance(hold, Blocked) and hold.repaired and status != DROPPED:
        return Refusal(
            "repair-blocked",
            f"{slug} is blocked: its record was repaired with a loss, and only the owner's "
            "go on lifts that block",
            f"lem task repair {slug} --confirmed on his word; a drop ends it",
        )
    stopped = review_stop.waiting(task)
    if stopped is not None and status != DROPPED:
        return stop_refusal(slug, stopped.why, stopped.fix)
    return None


def stop_refusal(slug: str, why: str, fix: str) -> Refusal:
    """The refusal of a move while the stop after review rounds that keep leaving a must-fix
    waits for the owner: the stop's `why`, and the way on `fix` before a drop."""
    return Refusal(
        "review-stop",
        f"{slug} waits for the owner: {why}, and only his answer lifts that stop",
        f"{fix}; a drop ends it",
    )


def unheld_stop(record: Record, status: Status) -> Refusal | None:
    """The stop's refusal of every move but a drop while the rule stops the task and its hold
    is not on it, also for a task a move took out of its landing: with no hold after an update
    across the third round, or with the owner's wait for his read of the plan, until
    `lem land stop` puts the stop's hold on, which the way on names; and with another hold
    that comes first (`other_hold.first`) and that the move does not refuse itself, as a red
    base's block, which `lem land next` names. A move to the status the task is in passes under
    that other hold: it lifts the hold, the way on of a red base's block, and starts nothing."""
    task = record.task
    found = review_run.stop(record.landing) if record.landing else None
    if found is None or status == DROPPED or held_refusal(task, status) is not None:
        return None
    slug = task.slug
    other = other_hold.first(task, review_stop.waiting(task))
    if other and status == task.status:
        return None
    fix = f"lem land stop {slug} puts the stop's hold back for the owner's answer"
    if other:
        fix = f"lem land next {slug} names the way on of the hold that comes first"
    return stop_refusal(slug, review_stop.hold_of(slug, found, task.since).why, fix)


def landing_refusal(
    task: Task, status: Status, start_over: str | None
) -> Refusal | None:
    """Why a move of a task with its landing, or into it, is refused."""
    slug, now = task.slug, task.status
    if status in BY_LAND:
        return Refusal(
            MOVE,
            f"{status} is a status of the landing, which lem land moves itself",
            f"lem land next {slug} names the landing's step",
        )
    if start_over is not None and (status != READY or now not in LANDING):
        return Refusal(
            "start-over",
            f"--start-over gives a task with its landing back to ready; {slug} is {now}",
            f"lem task move {slug} {status}, with no --start-over",
        )
    if now in LANDING and status == READY and start_over is None:
        return Refusal(
            MOVE,
            f"{slug} is {now}: it is with its landing, and {WAKE}",
            "what the landing needs, lem land next says; --start-over WHY only where its "
            "refusal names it",
        )
    return None


def refusal(task: Task, status: Status, start_over: str | None) -> Refusal | None:
    """Why `lem task move` may not take `task` to `status`, or None."""
    slug, now = task.slug, task.status
    if now in ENDED:
        return Refusal(
            "ended",
            f"{slug} is {now}, and an ended task stays ended: {WAKE}",
            "new work for it is a new ask (/lem new), with a slug of its own",
        )
    found = held_refusal(task, status) or landing_refusal(task, status, start_over)
    if found is not None or status == now:
        return found
    allowed = MOVES.get(now, "").split()
    if status in allowed:
        return None
    listed = ", ".join(allowed)
    if now in LANDING:
        return Refusal(
            MOVE,
            f"{slug} is {now}: it is with its landing, and {WAKE}",
            f"lem land next {slug} names the landing's step",
        )
    return Refusal(
        "move",
        f"{slug} is {now}: lem task move takes it to {listed}, not to {status}",
        "the table of statuses is the design's part 3; lem task show SLUG says where it is",
    )


def gate(record: Record, status: Status, every: tuple[Record, ...]) -> Refusal | None:
    """The refusals that read past the task: a queue a move may not go around (the owner's
    word or the end of the task it waits for lifts it), and a track that no longer changes
    once the task's pull request exists. The stop with no hold on the task is
    `move_write.moved`'s."""
    task = record.task
    if task.status == "queued" and status in {"shaping", "building"}:
        return queue.behind(task, every)
    pull = record.landing.pull if record.landing else None
    if status == "shaping" and pull is not None:
        return Refusal(
            MOVE,
            f"{task.slug} has its pull request {pull.url}: its track no longer changes",
            "a new request changes it (/lem new)",
        )
    return None
