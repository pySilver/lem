"""The hold of the reviewer's prompt, which only `lem seat prompt` puts and lifts, each write
under the task's lock and never on an ended task.

The command lifts only its own hold: a prompt hold of its prompt's words whose `since` is the one
it put or adopted (`Mine`). A move or a drop clears it as any hold, and a newer prompt hold of the
same words, put after such a move, has another `since`: the command then lifts nothing.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.kernel.errors import Fault, Refusal
from lem.model.landing import waits_for
from lem.model.task import holds
from lem.records.base import Frozen, Moment
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.holds import Blocked
    from lem.records.record import Record
    from lem.records.task import Task


class Mine(Frozen, frozen=True, kw_only=True):
    """The hold a command holds: its task, its prompt's words, and the moment it was put or
    adopted at."""

    slug: str
    words: str
    since: Moment

    def owns(self, task: Task) -> bool:
        """Whether the task, not ended, still holds this very hold."""
        hold = waits_for.prompt_of(task, self.words)
        live = task.status not in tasks.ENDED
        return live and hold is not None and hold.since == self.since


def ended(task: Task) -> None:
    """Refuse a task that has ended: nothing waits on its plan's talk."""
    if task.status in tasks.ENDED:
        raise Refusal(
            "ended",
            f"{task.slug} is {task.status}, so no hold of the reviewer's prompt goes on it",
            "stop the wait: the task has ended",
        )


def adopted(task: Task, words: str) -> Mine | None:
    """The prompt hold of `words` that the task holds, which a command stopped after its put
    left, taken as this command's own with its `since`; None when the task holds none."""
    found = waits_for.prompt_of(task, words)
    if found is None:
        return None
    return Mine(slug=task.slug, words=words, since=found.since)


def put(state: Path, slug: str, words: str, hold: Blocked) -> Mine:
    """Put `hold` on the task under its lock, or adopt a prompt hold of the same words that
    stands, with its `since`; refused on an ended task and while another hold stands."""
    after, _ = tasks.applied_if(state, slug, partial(putting, words, hold))
    found = waits_for.prompt_of(after.task, words)
    if found is None:
        raise Fault(f"the hold of the reviewer's prompt of {slug} is not on its record")
    return Mine(slug=slug, words=words, since=found.since)


def putting(words: str, hold: Blocked, record: Record) -> Record | None:
    """The record with `hold`; None for a prompt hold of `words` that stands, which the
    command adopts."""
    task = record.task
    ended(task)
    if waits_for.prompt_of(task, words) is not None:
        return None
    if task.hold is not None:
        raise Refusal(
            "held",
            f"{task.slug} holds another hold, so the reviewer's prompt puts none on it",
            "the owner answers the prompt in the reviewer's pane; lem task show "
            f"{task.slug} names the hold that stands",
        )
    return waits_for.put(record, hold)


def lift(state: Path, mine: Mine, line: str, now: Moment) -> bool:
    """Lift the command's own hold under the task's lock, with a move to the status the task
    has, `line` and its journal entry; False, with nothing written, when it is no longer its
    own."""
    change = partial(lifting, mine, line, now)
    _, written = tasks.applied_if(state, mine.slug, change)
    return written


def lifting(mine: Mine, line: str, now: Moment, record: Record) -> Record | None:
    """The record with its own hold lifted; None when it is no longer the command's."""
    task = record.task
    if not mine.owns(task):
        return None
    return holds.moved(record, status=task.status, line=line, now=now)
