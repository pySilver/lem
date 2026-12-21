"""The hold of a refusal that only the owner clears, in two `Blocked` forms told apart by the first
words of `why`, so that Lem 0.4.29 reads both. Neither changes the status: the landing waits,
`lem land start` refuses and the guard leaves the task alone.

A release hold allows only a drop until `store/release_wait.py` sees a newer Lem, and the server
then wakes the session (`board/duties/lifted.py`). A hold for the owner's step clears on his
go-on, a move to the same status (`model/task/holds.py`). Its prompt form (`prompt_of`) holds
while the reviewer's agent waits at a prompt only he answers, in a pane `lem seat prompt` names.

Any other `Blocked` hold with no `after` stops the task for the owner's word (`stop_of`): the
board then names the stop where he answers an open task, and offers no merge.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing.world import Due
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted
from lem.store.release_wait import OPENING, waited

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Task

# The opening of the `why` of the hold of the owner's step.
STEP = "waits for the owner's step:"
# The words after STEP of the hold of the reviewer's prompt, before the prompt's own words.
PROMPT = "the reviewer's agent waits at its prompt"
BLOCKED = "blocked"


def put(record: Record, hold: Blocked) -> Record:
    """The record with `hold` on its task, its status kept, and the hold in its journal at the
    hold's moment; a task that a hold keeps already stays as it is."""
    task = record.task
    if task.hold is not None:
        return record
    line = hold.why
    entry = StateNoted(at=hold.since, status=task.status, hold=BLOCKED, line=line)
    return replace(
        record, task=replace(task, hold=hold), journal=(*record.journal, entry)
    )


def of_release(
    slug: str, *, running: str, why: str, now: Moment, fix: str | None = None
) -> Blocked:
    """The hold of the task `slug` that waits for a release of Lem after `running`, the
    release that refused, for the refusal's `why`, with `fix`, what lifts it; with none, the
    fix of a release made on the owner's word, then the landing's step taken again."""
    landing = (
        f"a release of Lem after {running}, on the owner's word, lifts the hold; then "
        f"the task's session runs lem land next {slug} and takes the refused step again"
    )
    told = f"{OPENING} {running}: {why}"
    return Blocked(why=told, fix=fix or landing, since=now)


def of_step(task: Task, *, why: str, fix: str, now: Moment) -> Blocked:
    """The hold of `task` that waits for the owner's step `fix`, for the refusal's `why`; his
    go on, a move to the status the task has, clears it."""
    command = f'lem task move {task.slug} {task.status} --line "go on"'
    return Blocked(
        why=f"{STEP} {why}",
        fix=f"{fix}; on the owner's go on, {command} clears the hold",
        since=now,
    )


def of_prompt(*, words: str, side: str, session: str, now: Moment) -> Blocked:
    """The hold of the owner's step while the reviewer's agent waits at its prompt `words` in
    the pane `side` of the session named `session`: he answers it in that pane, and no go on
    is asked of him in a session."""
    return Blocked(
        why=f'{STEP} {PROMPT} "{words}" in the {side} pane of "{session}"',
        fix=(
            "the owner answers the prompt in that pane; the talk goes on by itself, with "
            "nothing to type in a session"
        ),
        since=now,
    )


def prompt_of(task: Task, words: str | None = None) -> Blocked | None:
    """The task's hold of the reviewer's prompt (`of_prompt`), of the prompt `words` when
    named; None for another hold or none."""
    hold = step_of(task)
    opening = f'{STEP} {PROMPT} "'
    if words is not None:
        opening = f'{opening}{words}" in the '
    return hold if hold is not None and hold.why.startswith(opening) else None


def released(record: Record, *, running: str, why: str, now: Moment) -> Record:
    """The record with the hold of a release after `running` (`of_release`), as `put` puts
    it."""
    hold = of_release(record.task.slug, running=running, why=why, now=now)
    return put(record, hold)


def stepped(record: Record, *, why: str, fix: str, now: Moment) -> Record:
    """The record with the hold of the owner's step `fix` (`of_step`), as `put` puts it."""
    return put(record, of_step(record.task, why=why, fix=fix, now=now))


def release_of(task: Task) -> str | None:
    """The release that the task's hold of a release waits to be passed, as `0.4.29`; None
    for another hold or none."""
    return waited(task.hold)


def step_of(task: Task) -> Blocked | None:
    """The task's hold of the owner's step; None for another hold or none."""
    hold = task.hold
    if isinstance(hold, Blocked) and hold.why.startswith(f"{STEP} "):
        return hold
    return None


def held(task: Task) -> Blocked | None:
    """The task's hold of either form; None for another hold or none."""
    hold = task.hold
    if release_of(task) is not None and isinstance(hold, Blocked):
        return hold
    return step_of(task)


def stop_of(task: Task) -> Blocked | None:
    """The task's block that stops it for the owner's word: a `Blocked` hold with no `after`
    that is neither form of `held`. While it stands, the board names the stop where he answers
    and offers no merge; None for another hold or none."""
    hold = task.hold
    if not isinstance(hold, Blocked) or hold.after is not None:
        return None
    return hold if held(task) is None else None


def due(record: Record) -> Due | None:
    """The wait on the task's hold of either form, with its `why` and its `fix`; None while
    neither stands."""
    hold = held(record.task)
    if hold is None:
        return None
    return Due(step="wait", why=f"{hold.why}; {hold.fix}")
