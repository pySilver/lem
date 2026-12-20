"""What a queued task waits for: each task named by `Task.after` that has not landed nor been
answered, and the refusal that says so (`project.cmd_may_start` on `main`). A dropped one comes
first, since only the owner's word gets past it, but in a task that runs without him: its
session decides it once no task it waits for still runs (`decide_dropped.py`), and its read
again, which takes the task out of the queue, is that decision.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.owner import way
from lem.model.task import decide_dropped, feature_parts

if TYPE_CHECKING:
    from lem.records.record import Record
    from lem.records.task import Task

# The ends of a task that end a wait for it.
STARTED = frozenset(("landed", "answered"))
DROPPED = decide_dropped.DROPPED
type Waits = tuple[tuple[str, str], ...]


def word(slug: str) -> str:
    """The command of the owner's "start SLUG now", with his words to put in."""
    return f'lem task start {slug} --words "HIS WORDS"'


def waited(task: Task, every: tuple[Record, ...]) -> Waits:
    """Each task `task` waits for that has not landed nor been answered, with its status, in
    the order of `Task.after`; `no task` for a name no record has. A task that went on in
    another task of `after` is not waited for: the one it went on in is."""
    statuses = {record.task.slug: record.task.status for record in every}
    gone = feature_parts.went_on(task, (record.task for record in every))
    found = {
        after: statuses.get(after, "no task")
        for after in task.after
        if after not in gone
    }
    return tuple(pair for pair in found.items() if pair[1] not in STARTED)


def behind(task: Task, every: tuple[Record, ...]) -> Refusal | None:
    """Why a task queued after others may not start yet, or None: a dropped one first, which
    only the owner's word gets past; in a task that runs without him, the tasks that still run
    first, then the dropped ones, which its session decides while the task is queued. Its read
    again takes it out of the queue, and a dropped part a feature keeps in `after` holds it no
    more."""
    waits = holding(task, every)
    if not waits:
        return None
    if not any(status == DROPPED for _, status in waits):
        return still_queued(task, waits)
    if not way.autonomous(task):
        return after_dropped(task, waits)
    which = ", and ".join(map(described, waits))
    return decide_dropped.decided(task, which)


def holding(task: Task, every: tuple[Record, ...]) -> Waits:
    """The tasks that hold the queued task now, with their status, in the order of
    `Task.after`: each one `waited` gives, but in a task that runs without the owner only
    those that still run while any does, since its session decides a dropped one after them."""
    waits = waited(task, every)
    if not way.autonomous(task):
        return waits
    running = tuple(pair for pair in waits if pair[1] != DROPPED)
    return running or waits


def session_refusal(task: Task, every: tuple[Record, ...]) -> Refusal | None:
    """Why the queued task's session cannot open or take its turn. The session can take
    its turn to decide a dropped dependency before the task itself can start."""
    refused = behind(task, every)
    if refused is None or refused.code == decide_dropped.DECIDE:
        return None
    return refused


def after_dropped(task: Task, waits: Waits) -> Refusal:
    """The refusal of a task queued after one that was dropped: the owner's word decides."""
    slug = task.slug
    ordered = sorted(waits, key=lambda pair: pair[1] != DROPPED)
    which = ", and ".join(map(described, ordered))
    return Refusal(
        "after-dropped",
        f"{slug} is queued after {which}. A dropped task leaves it waiting for "
        f'the owner\'s word, "start {slug} now" or /lem drop {slug}',
        f"on his word, {word(slug)}; on his drop, lem task move {slug} dropped",
    )


def still_queued(task: Task, waits: Waits) -> Refusal:
    """The refusal of a task queued after tasks that run still, each with its status."""
    names = " and ".join(pair[0] for pair in waits)
    which = ", and ".join(map(described, waits))
    ends = names if len(waits) == 1 else f"each of {names}"
    return Refusal(
        "queued",
        f"{task.slug} is queued after {which}: it starts when {ends} is landed or answered",
        lifted(task, names),
    )


def described(pair: tuple[str, str]) -> str:
    """A task waited for, with its status."""
    after, status = pair
    return f"{after}, which is {status}"


def lifted(task: Task, names: str) -> str:
    """How a queue is lifted: the read again with no `--after` for a need, his word for his
    order."""
    slug = task.slug
    if task.order is not None:
        return f"only his word removes his order: {word(slug)}"
    return (
        f"when it no longer needs the result of {names}, lem task read {slug} again "
        "with no --after"
    )
