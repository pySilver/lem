"""The lines of `questions.jsonl` for a wait of the owner that a write of a task's record began
or ended: an owner's hold, a breaker and a block, also under his park, which ends no wait. A
wait is one question, named by what it is and when it began; his answer is the decision of his,
the answer to a question, his note to the criteria or his word on the persona read that the
same write put on the record."""

from typing import TYPE_CHECKING

from lem.kernel import clock
from lem.records.counted import Asked, Ended
from lem.records.decisions import Breaker
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked
from lem.store.count_words import answered, one_line, seconds, taken

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import datetime

    from lem.records.counted import How, Line, On
    from lem.records.holds import Hold
    from lem.records.record import Record
    from lem.records.task import Task

type Wait = OwnerHold | BreakerHold | Blocked


def waiting(hold: Hold | None) -> Wait | None:
    """The wait of the owner that `hold` keeps, also under his park."""
    held = hold.held if isinstance(hold, Parked) else hold
    return held if isinstance(held, OwnerHold | BreakerHold | Blocked) else None


def on_of(wait: Wait) -> On:
    """What the wait is."""
    if isinstance(wait, OwnerHold):
        return wait.on
    return "breaker" if isinstance(wait, BreakerHold) else "blocked"


def key_of(wait: Wait | None) -> str | None:
    """The id of the wait's question: what it is, its breaker, and when it began."""
    if wait is None:
        return None
    number = f":{wait.number}" if isinstance(wait, BreakerHold) else ""
    return f"{on_of(wait)}{number}:{clock.compact(wait.since)}"


def waits(before: Record, after: Record, now: datetime) -> Iterator[Line]:
    """The end of the wait the write took away, and the start of the one it put."""
    old = waiting(before.task.hold)
    new = waiting(after.task.hold)
    if key_of(old) == key_of(new):
        return
    if old is not None:
        yield ended(old, (before.task, after.task), now)
    if new is not None:
        yield Asked(
            at=new.since,
            task=after.task.slug,
            id=str(key_of(new)),
            on=on_of(new),
            words=asked_words(new, after.task),
        )


def asked_words(wait: Wait, task: Task) -> str:
    """What the wait asks: the hold's line, the block and its fix, or the breaker's cause."""
    if isinstance(wait, OwnerHold):
        return one_line(wait.line)
    if isinstance(wait, Blocked):
        return one_line(wait.why, "Fix:", wait.fix)
    breakers = (one for one in task.decisions if isinstance(one, Breaker))
    causes = [one.what for one in breakers if one.id == wait.number]
    return one_line(*causes) or f"breaker {wait.number}"


def ended(wait: Wait, tasks: tuple[Task, Task], now: datetime) -> Ended:
    """The end of `wait` by the write from the first of `tasks` to the second: the task
    dropped, his answer on the record, or neither."""
    before, after = tasks
    words = answer_words(before, after)
    how: How = "cleared" if words is None else "answered"
    if after.status == "dropped" and before.status != "dropped":
        how = "dropped"
    return Ended(
        at=now,
        task=after.slug,
        id=str(key_of(wait)),
        on=on_of(wait),
        how=how,
        waited=seconds(wait.since, now),
        words=words,
    )


def answer_words(before: Task, after: Task) -> str | None:
    """His answer that the write put on the record, or None."""
    mine = [one for one in taken(before, after) if one.by == "owner"]
    said = [answer for _, answer in answered(before, after)]
    change = after.criteria.change
    skip = after.criteria.skip
    if mine:
        return one_line(mine[-1].chose, "—", mine[-1].why)
    if said:
        return one_line(said[-1].label, said[-1].note)
    if change is not None and change != before.criteria.change:
        return one_line(change.words)
    if skip in {"yes", "no"} and skip != before.criteria.skip:
        return f"skip the persona read: {skip}"
    return None
