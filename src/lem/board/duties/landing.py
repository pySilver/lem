"""A duty of the board server: the fixed steps of a landing that prepares, which the server
takes itself, as the plan's step 5 says ("Code takes each fixed step of a landing; an agent is
asked only to judge"): a start, a base that is a clean rebase (with the setup when the base came
in) and the checks, by the rule of who takes a due step (`model/landing/taker.py`, `fixed.py`).

For each task `ready` or `landing` whose landing prepares, with no hold and no builder at work,
and whose step lock nobody holds, the duty starts `lem serve take SLUG` in a process of its own
and does not wait for it: the process looks at the record and the world, and runs the due step
when the rule gives it to the server, under the same step lock and task lock as a session's own
command (`app/landing/server_step.py`). Nothing long runs in the duty's thread; how many check
runs go at a time is the gate's rule, which the run waits at as any run does.

The due step and who takes it come from the record and the world, never from this memory. The
memory only keeps one process for a task at a time, and one for each revision of its record: a
process that took a step wrote the record, so the next tick looks again; one that found the
session's step or the owner's changed nothing, and the next look waits for the record to
change; one that ended with a refusal or a fault waits `memory.RETRY` for the same revision,
with one line in the server's log. A server that starts again keeps none of this: a process of
the server before it holds the step lock, and none starts beside it; a run that ended while no
server ran is on the record (`Checked`, `check-end`), and the next look finds the step after it.
A conflict, a failed setup, a red run or another refusal is on the record as the step writes it,
and the rule then gives the step to the session: this duty repairs nothing.
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.owner import releases
from lem.board.duties.memory import Taking
from lem.model.landing import fixed
from lem.store import places, steps, survey

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.board.duties.memory import Child
    from lem.records.record import Record

# What the process takes from the server's environment, and what it does not: the import path
# of the server's own start, which would reach the project's commands of the checks, and the
# session and plugin of the task that started the server. The task the process runs for is
# its task, as in the task's own session.
DROPPED = (
    "PYTHONPATH",
    "LEM_PLUGIN_ROOT",
    "AGTERM_SESSION_ID",
    "AGT_SESSION_ID",
)
TASK = "LEM_TASK"


def tick(duty: Duty) -> None:
    """Start the look of each task whose fixed landing step may be the server's, one process
    for a task at a time."""
    records = releases.with_stops(survey.records(duty.state).readable)
    for record in records:
        if free(duty.state, record):
            looked(duty, record)


def free(state: Path, record: Record) -> bool:
    """Whether the task's step may be the server's, from its record (`fixed.kept`), and no live
    process holds its step lock: a step of its session, or of this server or the one before
    it."""
    if fixed.kept(record) is not None:
        return False
    lock = places.task_folder(state, record.task.slug) / steps.LOCK
    return steps.holder_of(lock) is None


def looked(duty: Duty, record: Record) -> None:
    """Start the task's process, unless one runs, one looked at this revision, or one failed
    at it within the retry's wait."""
    slug, revision = record.task.slug, record.revision
    if not due(duty, slug, revision):
        return
    child = spawned(duty.checkout, slug)
    duty.kept.taking[slug] = Taking(slug=slug, revision=revision, child=child)


def due(duty: Duty, slug: str, revision: int) -> bool:
    """Whether a process may start for the task at this revision of its record."""
    found = duty.kept.taking.get(slug)
    if found is None:
        return True
    code = ended(duty, found)
    if code is None:
        return False
    if found.revision != revision:
        return True
    if not code:
        return False
    return duty.kept.due(found.key, duty.now)


def ended(duty: Duty, found: Taking) -> int | None:
    """The process's exit once it ended, else None; a failure is noted once, with its retry's
    wait and one line in the server's log."""
    code = found.child.poll()
    if code is None or found.noted:
        return code
    found.noted = True
    if code:
        duty.kept.ended(found.key, duty.now, ran=False)
        duty.say(
            f"the server's `lem serve take {found.slug}` ended with exit {code}, and it looks "
            f"again when the task's record changes, or in a few minutes; `lem land next "
            f"{found.slug}` names the step"
        )
    return code


def spawned(checkout: Path, slug: str) -> Child:
    """Start `lem serve take SLUG` of this install for the workspace of `checkout`, in a session
    of its own, so that a stop of the server ends no step; its standard error is the server's
    log, and what it prints is on the record."""
    own = Path(sys.executable).parent / "lem"
    return subprocess.Popen(
        [str(own), "--repo", str(checkout), "serve", "take", slug],
        cwd=checkout,
        env=environ_of(slug),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        start_new_session=True,
    )


def environ_of(slug: str) -> dict[str, str]:
    """The server's environment for the process of the task `slug`, with none of DROPPED and
    the task as `LEM_TASK`."""
    kept = {name: os.environ[name] for name in os.environ if name not in DROPPED}
    return {**kept, TASK: slug}
