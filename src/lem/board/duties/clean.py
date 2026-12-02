"""A duty of the board server: the fixed part of a landed task's cleanup, which the server takes
itself, as the plan's step 5 says ("Code takes each fixed step of a landing").

A landed task whose record says that its cleanup is due (`phases.settled`, the rule of `lem land
next`), with no hold and its worktree there, is cleaned as `lem land clean SLUG` cleans it
(`app/landing/clean_server.py`): its worktree, its branch and the forge's copy go, each
only as the cleanup allows, under the same step lock and task lock as the session's own cleanup,
and the record says the server took it. It needs no session and no agterm. It runs in a thread of
its own, as the server's merge does, since it reads origin and the forge: no other duty waits on
it, and a second start finds the first one still running. The record says what is due, so a
server that starts again takes a cleanup it did not finish.

What the cleanup refuses and the owner or the session must answer (a worktree with changes of its
own, a branch the forge did not merge) goes on the record and is the task's row of "Waits for
you"; the server does not try it again. Any other failure waits `memory.RETRY`. A task with a
tracker ticket, a feature and a part of one stay with their session, whose cleanup has steps of
its own (the tracker's, the feature's branch). The session's own part (the project's steps for a
removed worktree, the plan talk's pair, the nap, its close) stays the session's: the `merged` wake
still goes (`conflict.py`).
"""

import threading
from typing import TYPE_CHECKING

from lem.app.landing import clean_server
from lem.app.owner import releases
from lem.app.tasks import parts
from lem.kernel.errors import Fault, Refusal
from lem.model.landing import phases
from lem.store import survey

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.records.record import Record


def tick(duty: Duty) -> None:
    """Start the cleanup of each landed task that the server takes."""
    records = releases.with_stops(survey.records(duty.state).readable)
    for record in records:
        if owed(duty, record):
            started(duty, record.task.slug)


def owed(duty: Duty, record: Record) -> bool:
    """Whether the server takes the task's cleanup now."""
    task = record.task
    landing = record.landing
    if task.status != "landed" or task.hold is not None or landing is None:
        return False
    if landing.unclean is not None or task.ticket is not None or task.part_of:
        return False
    due = phases.settled(record)
    if due is None or due.step != "clean":
        return False
    there = duty.here.worktree(task.slug) is not None
    return there and not parts.named(duty.state, task)


def started(duty: Duty, slug: str) -> bool:
    """Start the task's cleanup in a thread, unless it failed within the retry's wait."""
    key = ("clean", slug)
    if not duty.kept.due(key, duty.now):
        return False
    run = threading.Thread(
        target=ran, args=(duty, slug), name=f"clean {slug}", daemon=True
    )
    return duty.kept.start_clean(slug, run)


def ran(duty: Duty, slug: str) -> None:
    """The cleanup, and its end in the server's log."""
    key = ("clean", slug)
    try:
        clean_server.run(duty.checkout, slug)
    except (Refusal, Fault) as error:
        duty.kept.ended(key, duty.now, ran=False)
        duty.say(f"the server's cleanup of {slug} did not go: {error}")
        return
    duty.kept.ended(key, duty.now, ran=True)
    duty.say(
        f"the server ran `lem land clean {slug}`: its worktree and branch are gone"
    )
