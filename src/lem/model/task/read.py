"""The read of a request (`lem task read`): its shape on the record, and the queue and the wait
it asks for (the fixed lines `type:`, `then:`, `after:` and `the owner's order:` on `main`).

`--after` queues the task behind others, a task each time it is given; `--order` keeps the
owner's words, and with no task named the order waits for his answer (`owner: order`), in his
Inbox in a task that runs without him; a night's task may not put that wait, and no task that runs
without him may put his one question (`read_unasked.py`). The hold's line keeps the words of the
question on the order, as it keeps those of the request's one question (`read_question.py`), so
that a move of the talk to his Inbox asks what the terminal asked. A read that clears or replaces a
hold whose question a moved ask carries is his answer to that question too, written in the same
write (`model/asks/moved_holds.py`). A read again with no `--after` lifts a queue by a need that
went, and one by his order once each task
it drops landed or was answered; before that, his order is lifted by his word alone (`lem task
start`). In a task that runs without him, the read again lifts a task that was dropped too,
since its session decides it (`decide_dropped.py`). A feature's parts stay in its `after`, and it
waits for each part that has not ended (`read_parts.py`), but a part that was dropped in a
feature that runs without him: its session decides that one too. What a read again keeps of the read
before is `read_again.py`'s.

`--plan-only` and `--build` record the owner's answer to the stop after the plan, which the first
questions of an interview ask with Lem's guess; a task that runs without him takes the build and
asks nothing, so `--plan-only` is refused there (`read_unasked.py`).
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import moved_holds
from lem.model.task import (
    decide_dropped,
    feature_parts,
    holds,
    read_again,
    read_question,
    read_unasked,
    table,
)
from lem.model.task.behind import after_dropped, word
from lem.model.task.read_parts import Parts, unended
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Shape, Status, Task

type Wait = Literal["criteria", "interview", "request"]

READABLE = frozenset(("shaping", "queued"))
ORDER_WAIT = "the order waits for the owner"
WAITS = MappingProxyType(
    {
        "criteria": "the criteria wait for the owner",
        "interview": "the interview waits for the owner",
        "request": "the request waits for the owner",
    }
)


class Queue(Frozen, frozen=True, kw_only=True):
    """What the read asks of the queue and of the owner: the tasks it waits for, his order in
    his words, what waits for his answer, and for the read's one question its words, which the
    hold's line keeps so that his row, his Inbox and a session that takes the task up show it;
    and his answer to the stop after the plan, `stop`: True for the stop (`--plan-only`), False
    for the build (`--build`), None to keep the record's stop as it is."""

    after: tuple[str, ...] = ()
    order: str | None = None
    wait: Wait | None = None
    question: str | None = None
    stop: bool | None = None


def parts_of(task: Task, named: Iterable[Task]) -> Parts:
    """The parts of `task` among the tasks its `after` names (`named`): the parts it keeps,
    and each one that has not landed nor been answered, but one that went on in another part
    (`feature_parts.went_on`) and, in a task that runs without the owner, one that was dropped,
    since its session decides that one (`decide_dropped.py`); and each task of its `after` that
    has not landed nor been answered or been lifted by the same rule for dropped tasks."""
    tasks = tuple(named)
    found = feature_parts.named_parts(task, tasks)
    gone = feature_parts.went_on(task, tasks)
    statuses = {one.slug: one.status for one in tasks}
    waits = unended((slug for slug in found if slug not in gone), statuses)
    return Parts(
        slugs=found,
        waits=decide_dropped.his_word_lifts(task, waits, statuses),
        unended=unended(
            decide_dropped.his_word_lifts(task, task.after, statuses), statuses
        ),
    )


def refusal(
    record: Record,
    queue: Queue,
    others: Mapping[str, Status],
    parts: Parts,
) -> Refusal | None:
    """Why the read may not be written: the task is past its shape, it puts a wait of the
    owner's that a task that runs without him may not hold (`read_unasked.py`), its queue names
    itself or no
    task, or it drops the queue of his order."""
    task = record.task
    slug = task.slug
    order_held = queue.order is not None and not queue.after
    held = (
        table.held_refusal(task, task.status)
        or read_question.refusal(queue.wait, queue.question, order=order_held)
        or read_unasked.refusal(task, queue.wait, order_held=order_held)
        or read_unasked.stop_refusal(task, stop=queue.stop)
    )
    if held is not None:
        return held
    if task.status not in READABLE:
        return Refusal(
            "status",
            f"{slug} is {task.status}: its read is written while it is shaping or queued",
            f"lem task move {slug} shaping first, when its read changes",
        )
    for one in queue.after:
        if one == slug or one not in others:
            return Refusal(
                "after",
                f"--after names the task {slug} waits for, and {one} is no other task "
                "here",
                "lem task list names the tasks",
            )
    return removal_refusal(task, queue, others, parts.slugs)


def removal_refusal(
    task: Task,
    queue: Queue,
    others: Mapping[str, Status],
    kept: tuple[str, ...] = (),
) -> Refusal | None:
    """Only the owner's word removes an ordered dependency that has not landed nor been
    answered, or one that was dropped; one that ended met his order, and the read drops it. A
    feature's parts (`kept`) the read never removes. In a task that runs without him, the
    session's read again removes a dropped one itself (`decide_dropped.py`)."""
    taken = tuple(
        one for one in task.after if one not in queue.after and one not in kept
    )
    removed = decide_dropped.his_word_lifts(task, taken, others)
    if unended(removed, others) and task.order is not None:
        return Refusal(
            "order",
            f"{task.slug} is queued by the owner's order, and only his word removes it",
            word(task.slug),
        )
    dropped_names = (one for one in removed if others.get(one) == "dropped")
    dropped = tuple((one, "dropped") for one in dropped_names)
    return after_dropped(task, dropped) if dropped else None


def moved_to(after: tuple[str, ...]) -> tuple[Status, str]:
    """Where the read moves the task, and the journal's line: queued behind `after`, or
    shaping."""
    if not after:
        return "shaping", "the queue is lifted"
    names = " and ".join(after)
    return "queued", f"queued after {names}"


def queued(record: Record, queue: Queue, now: Moment, parts: Parts) -> Record:
    """The record with the queue the read asks for, its parts kept: queued behind `after`
    and each part not ended, or shaping; with his order while a task of it has not ended, else
    the read's (`read_again.order_kept`)."""
    task = record.task
    status, line = moved_to(parts.waited(queue.after))
    renewed = status == "queued" and task.after != parts.after(queue.after)
    task = replace(
        task,
        after=parts.after(queue.after),
        order=read_again.order_kept(
            task, read_again.Again(order=queue.order, unended=parts.unended)
        ),
    )
    if renewed:
        task = replace(task, since=now)
    record = replace(record, task=task)
    if renewed or status != task.status:
        return holds.moved(record, status=status, line=line, now=now)
    return record


# The fast track and the standard track, as an answer's words name them.
TRACKS = MappingProxyType({"small": "the fast track", "full": "the standard track"})


def answer_words(task: Task) -> str:
    """The read as the owner's answer to the question of a hold: its type and track, and the
    tasks it is queued after, or no order."""
    shape = task.shape
    track = TRACKS[shape.track] if shape else ""
    said = f"{shape.type}, {track}" if shape else "read"
    names = " and ".join(task.after)
    queue = f"queued after {names}" if names else "no order"
    return f"{said}, {queue}"


def read(
    record: Record,
    *,
    shape: Shape,
    queue: Queue,
    now: Moment,
    parts: Parts,
) -> Record:
    """The record of `waited`, and the moved question that carried the hold the read cleared
    or replaced answered by the read (`moved_holds.py`)."""
    done = waited(record, shape=shape, queue=queue, now=now, parts=parts)
    task = moved_holds.answered(record.task, done.task, answer_words(done.task), now)
    return replace(done, task=task)


def waited(
    record: Record,
    *,
    shape: Shape,
    queue: Queue,
    now: Moment,
    parts: Parts,
) -> Record:
    """The record with its shape (`read_again.kept` makes it from the read before), the
    owner's answer to the stop after the plan (`stopped`), its queue, its parts kept, and what
    waits for the owner now: a criteria wait whose question holds the mark of the text his page
    showed stays, unless the read asks another wait of him; the order's wait keeps the words of
    its question on its line."""
    marked = read_again.marked_wait(record.task, queue.wait)
    shaped = replace(record, task=stopped(record.task, shape, stop=queue.stop))
    record = queued(shaped, queue, now, parts)
    if not queue.after and queue.order is not None:
        line = read_question.line_of(ORDER_WAIT, queue.question)
        return holds.waiting(record, on="order", line=line, now=now)
    if marked is not None:
        return replace(record, task=replace(record.task, hold=marked))
    wait = queue.wait
    if wait is not None:
        line = read_question.line_of(WAITS[wait], queue.question)
        return holds.waiting(record, on=wait, line=line, now=now)
    return replace(record, task=replace(record.task, hold=None))


def stopped(task: Task, shape: Shape, *, stop: bool | None) -> Task:
    """The task with its shape and the owner's answer to the stop after the plan: `--plan-only`
    sets the stop, `--build` clears it and the word of Lem 0.4.26 that set it, as his build does
    (`build_word.py`), and a read with neither keeps the stop as the record holds it, so that a
    read again for another reason does not clear a stop he chose."""
    shaped = replace(task, shape=shape)
    if stop is None:
        return shaped
    if stop:
        return replace(shaped, plan_only=True)
    return replace(shaped, plan_only=False, plan_only_word=False)
