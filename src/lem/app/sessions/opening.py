"""`lem session open`: open the task's session for the phase its record gives, with no focus, or
give the one that still carries it. Under the task's own lock (`session.lock` in its folder),
so that a click and a duty of the board never open two. When the session that carries the task
(`log.carrier`) still lives (`seen.Seen.carries`: listed, with an agent in the pane its open
names, or opened under a minute ago), that one is given with `already`, and the owner's own
session after its here shape never; a session whose agent ended leaves a shell, and the new one
opens beside it. Otherwise the brief (`session.md`) is written, and the session opens in the
main checkout, whose Claude Code setup (the plugin, the folder's trust, its settings) is the
developer's: the agent works in the task's worktree by its path. A queued task opens only once
its turn came (`queued.behind`), but a feature for its sync: it takes in its base while it
waits; and the hand-over under `update` of a session that carries its task (`queued.passes`). A
task whose record this Lem cannot read gets its session from `opening_unread.py`. An open that
Lem starts by itself waits while a task's session waits for the plan limit
(`limit_hold.checked`, just before the launch). A listed session that the look cannot place is
refused (`seen.Unplaced`): no second session opens beside one that may run.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import brief, limit_hold, log, placing, queued, seating, seen
from lem.app.sessions.acts import Open
from lem.app.sessions.phase import Phase
from lem.kernel import locks, paths
from lem.records.base import Frozen
from lem.store import tasks

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.task import Task

LOCK = "session.lock"


class Opened(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The task's session: its id, name and phase, whether it ran already, and where."""

    task: str
    session: str
    name: str
    phase: Phase
    already: bool
    workspace: str | None = None

    def said(self) -> str:
        """The line for the owner."""
        if self.already:
            return f"{self.task} already runs in the session `{self.name}`"
        return (
            f"{self.task} is open in its own session `{self.name}`, phase {self.phase}, at "
            "the end of the workspace"
        )


def open_session(
    here: Here, slug: str, why: str, replacing: str | None, now: datetime
) -> Opened:
    """Open the task's session, or give the one that carries it but `replacing`."""
    folder = here.folder(slug)
    tasks.read(here.where.state, slug)
    with locks.held(folder / LOCK):
        return opened_held(here, slug, why, replacing, now)


def opened_held(
    here: Here, slug: str, why: str, replacing: str | None, now: datetime
) -> Opened:
    """`open_session` under the task's lock, which the restart holds already."""
    task = tasks.read(here.where.state, slug).task
    phase = here.phase(task)
    if not queued.passes(here, task, why, replacing):
        queued.behind(here, task)
    running = already(here, task.slug, phase, replacing, now)
    if running is not None:
        return running
    limit_hold.checked(here, why, now)
    return launched(here, task, phase, why, now)


def already(
    here: Here, slug: str, phase: Phase, replacing: str | None, now: datetime
) -> Opened | None:
    """The session that carries the task (`log.carrier`) while it still lives, but the one
    `replacing`; refused for one whose pane the look cannot place."""
    acts = log.read(here.folder(slug))
    newest = log.carrier(acts)
    if newest is None or log.same(newest.session, replacing):
        return None
    pane = seen.look(here).carried(newest, acts, now)
    if isinstance(pane, seen.Unplaced):
        raise pane.refused(slug)
    if pane is None:
        return None
    return Opened(
        task=slug,
        session=newest.session,
        name=pane.name or newest.name,
        phase=phase,
        already=True,
        workspace=newest.workspace,
    )


def launched(here: Here, task: Task, phase: Phase, why: str, now: datetime) -> Opened:
    """Write the brief, open the session on the launch line, and put it on record."""
    made = placing.opening(here, task, line_for(here, task, phase, why))
    session = here.ports.terminal.open(made)
    noted = Open(
        at=now,
        session=session,
        name=task.slug,
        phase=phase,
        why=why,
        workspace=made.workspace,
        launch=True,
    )
    log.reached(here.folder(task.slug), noted)
    return Opened(
        task=task.slug,
        session=session,
        name=task.slug,
        phase=phase,
        already=False,
        workspace=made.workspace,
    )


def line_for(here: Here, task: Task, phase: Phase, why: str) -> str:
    """Write the brief, and give the launch line of the session's seat."""
    facts = brief.facts(here, task, phase, why)
    return launch_line(here, brief.write(here.folder(task.slug), facts))


def launch_line(here: Here, path: Path) -> str:
    """The launch line of the session's seat, `seats.session`, on the brief `path`: the agent,
    the model and the effort it names, Claude Code where no file names one."""
    checkout = here.where.checkout
    shown = seating.seat_of("session", checkout, here.home)
    seat = shown.selected()
    return here.ports.harness.launch(seat, str(path), checkout, paths.root())
