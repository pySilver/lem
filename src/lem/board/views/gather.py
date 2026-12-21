"""A workspace read once for a page (`board_model.Reader` on `main`): every task's record and what
lies beside it, the Inbox's record, and the mark of example tasks. The task frame alone, which a
click on a card asks for, reads what lies beside the record of the task it opens alone, and no
backlog (`alone`): its panel reads no other task's acts, session or branch.

This module reads the workspace through the store, the backlog (as the board server keeps it,
`backlog/kept.py`), the Inbox and the git port. `previews.py` reads what the requested page uses
of each task's folder: the files of the task it opens, and the bodies it shows. The views render
the `World` they make. The
terminal's list of sessions comes in from the server (`ask.Ask.listed`); with none, a board of
example tasks takes each session from Lem's acts alone (`sessions.from_acts`), and any other
board says that the sessions are not known. The lines of an open that wait come in from the server
too (`ask.Ask.lines`), as its tick judged them.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.board.views import (
    branch,
    inbox_read,
    looked,
    previews,
    sessions,
    world,
)
from lem.board.views.backlog import kept as shelves
from lem.store import places, survey

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.ask import Ask
    from lem.records.record import Record

DEMO = "demo"
WORKTREES = ".lem/worktrees"
UNKNOWN = "the task sessions are not known: the server has not asked the terminal yet"


def gather(
    checkout: Path,
    ask: Ask,
    read: survey.Survey | None = None,
    *,
    alone: bool = False,
) -> world.World:
    """The workspace of the main checkout `checkout` as the views read it. `alone` reads it
    for the task frame alone: the facts beside the record of the task the viewer opens, and of
    every other task its record alone, with no backlog (`World.whole`)."""
    state = checkout / places.STATE
    demo = (state / DEMO).is_file()
    records, unread = records_of(state, read)
    return world.World(
        viewer=ask.viewer,
        clock=ask.clock,
        version=ask.version,
        place=ask.place,
        tasks=tuple(
            task_of(checkout, record, ask, demo=demo, alone=alone) for record in records
        ),
        unknown=None if demo or ask.listed is not None else UNKNOWN,
        backlog=None if alone else shelves.shelved(checkout, ask),
        inbox=inbox_read.read(state),
        forge=looked.forge_of(state, records),
        demo=demo,
        problems=unread,
        unread=unread,
        whole=not alone,
        lines=ask.lines,
    )


def task_of(
    checkout: Path, record: Record, ask: Ask, *, demo: bool, alone: bool
) -> world.Seen:
    """One task as the world holds it: whole, or its record alone when the world is read for
    the frame of another task."""
    if alone and record.task.slug != ask.viewer.task:
        return world.Seen(record=record)
    return seen_of(checkout, record, ask, branch_of(checkout, record, ask), demo=demo)


def records_of(
    state: Path, read: survey.Survey | None
) -> tuple[tuple[Record, ...], tuple[str, ...]]:
    """The records of the state folder `state` that read (`read`, or read now), and the line
    the board shows for each record that does not read."""
    read = survey.records(state) if read is None else read
    return read.readable, survey.warnings(state, read.unread)


def seen_of(
    checkout: Path, record: Record, ask: Ask, branched: branch.Branched, *, demo: bool
) -> world.Seen:
    """One task, what lies beside its record, and its branch's facts `branched`."""
    worktree = checkout / WORKTREES / record.task.slug
    where = places.task_folder(checkout / places.STATE, record.task.slug)
    acts = log.kept(where)
    session = sessions.of(record, acts, ask.listed, ask.clock.now, demo=demo)
    return previews.read(
        world.Seen(
            record=record,
            basis=ask.bases.for_task(record),
            acts=acts,
            head=branched.head,
            filed=branched.filed,
            worktree=(worktree / ".git").exists(),
            session=session,
            stop=sessions.stop_of(record, acts, session),
        ),
        ask.viewer,
        where,
        worktree,
    )


def branch_of(checkout: Path, record: Record, ask: Ask) -> branch.Branched:
    """The task's branch as the board server keeps it, else from one read of its tip; nothing
    when git is not asked or the task names no branch."""
    task = record.task
    kept = (ask.kept or {}).get(task.slug)
    if kept is not None:
        return kept
    if ask.git is None or not task.branch:
        return branch.Branched()
    return branch.at_tip(
        ask.git, checkout, ask.git.tip(checkout, task.branch), ask.place
    )
