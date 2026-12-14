"""The board server's duties across tasks: every TICK seconds, for each workspace on the list,
each duty of DUTIES in its order, one at a time, never on a request's path (`serve.forge_loop`
on `main`): the look at the forge first, the keeping of the state folder last.

Before the workspaces run, each tick takes off the list each path that is no folder, such as a
clone in a task's folder that the task deleted or a checkout on a volume that is not mounted,
with one line in the server's log for each; the next `lem` command in a checkout that comes back
puts it on the list again (`board/workspaces.py`). It takes off the line of the list only, never
a folder, a branch or a worktree, and a folder that is there with no `.lem/` stays, as one may
set Lem up there again. A failure of that drop is one line in the server's log, and the workspaces
still run.

Then, once for the tick and before the duties of every workspace, the step of the wait for the
plan limit (`app/sessions/limit_step.py`) looks at every workspace of the list whose ports bind,
tries the waiting panes and writes the record of the wait, so that the queue, the wakes and the
guard of the same tick read the record it just wrote. Its failure costs no duty: it is one line in
the server's log while its words hold, its traceback at most once an hour for a fault, and a
problem every board shows until a step runs again.

Each duty is a module of this folder with `tick(duty)`, found by its fixed path. One failure
costs no other: a workspace whose ports do not bind is its board's problem, and the next
workspace still runs; a failed look at the forge is its board's problem, and the duties, the
keeping and the next workspace still run; a failed duty is its board's problem, and the other
duties, the keeping and the next workspace still run; a failed keeping is one line in the
server's log. A duty that got no list of sessions from agterm says so in words of its own, with
no way on for the owner: the next tick runs it again. A failure that is no refusal is a fault
of Lem: its traceback goes to the server's log too, at most once an hour for each duty, and
each tick tries the step again. A failure of
the tick itself ends no server (`board/turns.py`). A workspace of example tasks (its state
folder holds `demo`) owes nothing.
"""

import os
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_projects
from lem.app.sessions import limit_step, seen
from lem.board import machine, workspaces
from lem.board.duties import context, memory, seams
from lem.board.turns import Turn
from lem.kernel import clock

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.store.places import Workspace

    type Bound = tuple[str, Workspace, Here | seams.Failure]

# How often the duties run, in seconds (`serve.FORGE_TICK` on `main`): a guess, short beside
# the forge's three minutes.
TICK = 20
NAME = "the duties"
DUTIES = (
    "lem.board.duties.forge",
    "lem.board.duties.text",
    "lem.board.duties.clean",
    "lem.board.duties.merge",
    "lem.board.duties.moved",
    "lem.board.duties.conflict",
    "lem.board.duties.queue",
    "lem.board.duties.sync",
    "lem.board.duties.lifted",
    "lem.board.duties.handovers",
    "lem.board.duties.guard",
    "lem.board.duties.lines",
    "lem.board.duties.prune",
)
# The look at the forge, whose failure the board words as its own, and the keeping, whose
# failure is a line in the server's log only.
LOOK = "forge"
LOOK_FAILURE = "forge-duty"
KEEP = "prune"
DEMO = "demo"
# The board's problem of a workspace whose ports do not bind, so that no duty of it runs.
BIND = "duties"
# The step of the wait for the plan limit, by its name in the server's log and its problem on
# every board; and what the server keeps of it between ticks, which is of no workspace.
LIMIT = "the plan limit"
LIMIT_PROBLEM = "plan-limit"
LIMIT_KEPT = memory.Kept()


def tick(home: Path, now: datetime | None = None) -> None:
    """Take off the list of Lem's home folder `home` each path that is no folder, then the step
    of the wait for the plan limit, then the duties once for each workspace of the list, with
    the server's environment."""
    moment = now or clock.now()
    cleared(home)
    listed = spaces(home)
    bound = tuple(binding(home, *one) for one in listed)
    waited(home, bound, moment)
    for one in bound:
        run(one, moment)


def binding(home: Path, name: str, space: Workspace) -> Bound:
    """The workspace `space` with its ports bound for this tick, or why they do not bind."""
    bind = partial(context.bound, space, os.environ, home)
    return name, space, seams.attempt(bind)


def run(bound: Bound, moment: datetime) -> None:
    """The duties of one workspace, unless its ports do not bind."""
    name, space, here = bound
    kept = memory.MEMORY.of(space.checkout)
    if isinstance(here, seams.Failure):
        seams.noted(
            kept, name, BIND, f"the board's duties do not run: {here.said}", here
        )
        return
    seams.noted(kept, name, BIND, None, None)
    ticked(context.Duty(name=name, here=here, now=moment, kept=kept))


def cleared(home: Path) -> None:
    """Take the gone folders off the list of Lem's home folder `home`; a failure is one line in
    the server's log, and the workspaces still run."""
    failed = seams.attempt(partial(dropped, home))
    if isinstance(failed, seams.Failure):
        context.said(
            NAME, f"the list of workspaces kept its gone folders: {failed.said}"
        )


def waited(home: Path, bound: tuple[Bound, ...], moment: datetime) -> None:
    """The step of the wait for the plan limit over the workspaces `bound`, its failure kept
    apart from every duty."""
    done = seams.attempt(partial(limit_step.stepped, grounded(home, bound, moment)))
    failed = done if isinstance(done, seams.Failure) else None
    problem = worded(LIMIT_PROBLEM, failed)
    seams.noted(LIMIT_KEPT, LIMIT, LIMIT_PROBLEM, problem, failed)
    memory.MEMORY.looped(LIMIT_PROBLEM, problem)


def grounded(
    home: Path, bound: tuple[Bound, ...], moment: datetime
) -> limit_step.Ground:
    """What the step of the wait works with: each workspace whose ports bind, the checkouts of
    those that do not, and Claude Code's own folder of the server's environment."""
    bound_heres = (one[2] for one in bound)
    heres = tuple(here for here in bound_heres if not isinstance(here, seams.Failure))
    unbound = (space for _, space, here in bound if isinstance(here, seams.Failure))
    return limit_step.Ground(
        home=home,
        heres=heres,
        kept=frozenset(str(space.checkout) for space in unbound),
        claude=claude_projects.home_of(os.environ),
        now=moment,
        say=partial(context.said, LIMIT),
    )


def dropped(home: Path) -> None:
    """Take off the list of Lem's home folder `home` each path that is no folder, each under
    the list's lock, with one line in the server's log for each; nothing on the disk changes."""
    for path in workspaces.listed(home):
        gone = not Path(path).is_dir()
        if gone and workspaces.changed(home, path, add=False):
            context.said(
                Path(path).name,
                f"the folder {path} is gone, so it leaves the board; "
                "a lem command in it puts it back on the board",
            )


def spaces(home: Path, host: str | None = None) -> Iterator[tuple[str, Workspace]]:
    """Each workspace of the list by its name, while Lem is set up in it, but one of example
    tasks."""
    host = host or machine.machine_name()
    for name, _ in workspaces.named(workspaces.listed(home), host):
        space = workspaces.found(home, host, name)
        if space is not None and not (space.state / DEMO).exists():
            yield name, space


def ticked(duty: context.Duty) -> None:
    """One workspace's tick: each duty, each failure kept apart."""
    for path in DUTIES:
        failed = seams.failure(path, duty)
        short = path.rsplit(".", 1)[-1]
        if short != KEEP:
            name = LOOK_FAILURE if short == LOOK else short
            seams.noted(duty.kept, duty.name, name, worded(short, failed), failed)
            continue
        seams.traced(duty.kept, duty.name, short, failed)
        if failed is not None:
            duty.say(f"lem prune failed: {failed.said}")


def worded(short: str, failed: seams.Failure | None) -> str | None:
    """The board's problem of a duty that failed, or None."""
    if failed is None:
        return None
    if short == LOOK:
        return f"the board's look at GitHub failed: {failed.said}"
    if isinstance(failed.error, seen.Unlisted):
        said = failed.error.said
        return (
            f"the board's duty {short} got no list of sessions from agterm: {said}. It "
            f"runs again by itself every {TICK} s, and nothing waits for the owner"
        )
    return f"the board's duty {short} failed: {failed.said}"


def turn(home: Path) -> Turn:
    """The duties as a loop of the server's life: a tick every TICK seconds."""
    return Turn(name=NAME, every=TICK, step=partial(tick, home))
