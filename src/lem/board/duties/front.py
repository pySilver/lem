"""A duty of the board server, called from the merge duty before its merges (`merge.tick`): the
run of the task at the front of the merge line on a moved base (`model/landing/front_round.py`).
It starts `lem land run SLUG --front` as a detached process, never a thread: the checks set
signal handlers and change the process's environment. A child of this server or the run lock
stops a second run, also across a restart. No run starts for a task with a hold, during its
merge or with the server's gate shut; after a fault or a run that took no start, the next waits.

The duty wakes the session once for a stop before the proposal, a task in `landing` too. A
conflict counts from the proposal and any other stop from its line, by tip and base, so that the
other duties find the wake and send no second. No wake goes for a parked task, during a turn of
the session, or once a proposal came after the stop.

A run that ended with no stop and left the lock free runs again while its due step is still the
server's; else the duty writes the lost run's stop (`front_end.lost`), and the session takes it.
"""

import os
import subprocess
import sys
from typing import TYPE_CHECKING

from lem.app.landing import front_end
from lem.app.owner import merge_look
from lem.app.sessions import waking
from lem.board.duties import wakes
from lem.kernel import paths
from lem.model.landing import front_round, front_stop
from lem.model.owner import due
from lem.records.holds import Parked, ReleaseHold
from lem.records.journal.task import StateNoted
from lem.store import front_lock, places, tasks

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.owner.merge_bases import Bases
    from lem.board.duties.context import Duty
    from lem.board.duties.merge_wakes import Line
    from lem.records.record import Record

LOG = "front-run.log"
WHY = "refused"


def tick(duty: Duty, line: Line) -> None:
    """Forget the runs that ended, give back each round whose run ended with no stop line, wake
    each session whose run stopped, once, and start the run of each task whose due step of the
    front's run is the server's."""
    every = duty.every()
    reaped(duty, every)
    for record in every:
        lost(duty, record, line)
    for record in every:
        stopped(duty, record, line.bases)
    for record in every:
        if serves(record, line):
            started(duty, record)


def reaped(duty: Duty, every: tuple[Record, ...]) -> None:
    """Forget each run this server started that ended: one that ended with a fault, or that
    wrote no start line of a round since it began, waits `memory.RETRY`."""
    fronts = duty.kept.fronts
    for slug, (process, began) in tuple(fronts.items()):
        if process.poll() is not None:
            fronts.pop(slug)
            ran = process.returncode == 0 and began_round(every, slug, began)
            duty.kept.ended(key_of(slug), duty.now, ran=ran)


def lost(duty: Duty, record: Record, line: Line) -> None:
    """Read again for a stop the run may have written since the tick. With no child, lock holder or
    server step left, record a lost run's stop (`front_end.lost`) so the session gets one wake.
    A live run across a restart still holds the lock.
    """
    slug = record.task.slug
    if slug in duty.kept.fronts or not front_round.running(record):
        return
    if front_lock.holder(duty.state, slug) is not None:
        return
    now = tasks.read(duty.state, slug)
    if serves(now, line) or not front_end.lost(duty.state, slug):
        return
    duty.say(
        f"lem land run {slug} --front ended with no stop line: the session takes it"
    )


def began_round(every: tuple[Record, ...], slug: str, began: datetime) -> bool:
    """Whether the task `slug` of `every` has a start line of the server's run written at
    `began` or after."""
    entries = (entry for one in every if one.task.slug == slug for entry in one.journal)
    lines = (entry for entry in entries if isinstance(entry, StateNoted))
    starts = (entry for entry in lines if entry.line == front_stop.START)
    return any(entry.at >= began for entry in starts)


def serves(record: Record, line: Line) -> bool:
    """Whether the task's due step is a step of the front's run that the server takes, by the
    board's rule over its record and the basis of the tick."""
    if record.task.slug != line.holder and front_round.opened(record) is None:
        return False
    return due.serves_front(merge_look.look(record, line.bases.for_task(record)))


def started(duty: Duty, record: Record) -> None:
    """Start the server's run of the task as a process of its own, unless it may not start
    now."""
    slug = record.task.slug
    if not free(duty, record):
        return
    try:
        process = launched(duty, slug)
    except OSError as error:
        duty.kept.ended(key_of(slug), duty.now, ran=False)
        duty.say(f"lem land run {slug} --front did not start: {error}")
        return
    duty.kept.fronts[slug] = (process, duty.now)
    duty.say(f"lem land run {slug} --front: the server's run at the front started")


def free(duty: Duty, record: Record) -> bool:
    """Whether a run of the task may start now: no hold, no merge of it by this server, no run
    of it that lives, its run lock free, its last failed run past `memory.RETRY`, and the
    server's gate open."""
    slug, kept = record.task.slug, duty.kept
    if record.task.hold is not None or slug in kept.fronts:
        return False
    if slug in kept.running():
        return False
    if not kept.due(key_of(slug), duty.now):
        return False
    gate = kept.gate
    if gate.stopping or gate.unnamed is not None:
        return False
    return front_lock.holder(duty.state, slug) is None


def launched(duty: Duty, slug: str) -> subprocess.Popen[bytes]:
    """`lem land run SLUG --front` of this install, in a session of its own with no terminal,
    its output in the task's folder."""
    words = ("--repo", str(duty.checkout), "land", "run", slug, "--front")
    command = [sys.executable, "-B", "-P", "-s", "-m", "lem", *words]
    log = places.task_folder(duty.state, slug) / LOG
    environ = {**os.environ, "PYTHONPATH": str(paths.PACKAGE.parent)}
    with log.open("ab") as output:
        return subprocess.Popen(
            command,
            cwd=duty.checkout,
            env=environ,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )


def stopped(duty: Duty, record: Record, bases: Bases) -> None:
    """Wake the task's session once after a stop line of the server's run, when no turn of it
    runs now."""
    slug = record.task.slug
    aim = owed(record, bases)
    if aim is None or aim.since is None:
        return
    if wakes.since(duty, slug, aim.since, (aim.why,)):
        return
    if not wakes.turning(duty, slug):
        wakes.aimed(duty, slug, aim)


def owed(record: Record, bases: Bases) -> waking.Aim | None:
    """The wake the task's session is owed for the newest stop line of the server's run; None
    when there is none, a proposal came after it, or the task is parked or ended."""
    line = front_stop.newest(record, front_stop.STOPS)
    proposed = record.landing.proposed if record.landing else None
    if line is None or proposed is None or not waits(record):
        return None
    if proposed.at > line.at:
        return None
    base = bases.for_task(record).base
    if line.line == front_stop.CONFLICT:
        since = proposed.at
        return waking.Aim(why="conflict", head=proposed.tip, base=base, since=since)
    return waking.Aim(why=WHY, head=line.head, base=base, since=line.at)


def waits(record: Record) -> bool:
    """Whether the task's session may be woken for a stop: open or landing, and not parked."""
    task = record.task
    held = isinstance(task.hold, Parked | ReleaseHold)
    return task.status in {"open", "landing"} and not held


def key_of(slug: str) -> tuple[str, ...]:
    """What a run that failed waits under."""
    return ("front", slug)
