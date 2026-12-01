"""A workspace read once for a page (`board_model.Reader` on `main`): every task's record and what
lies beside it, the owner's presence, the Inbox's record, and the mark of example tasks.

This module reads the workspace through the store, the backlog, the Inbox and the git port.
`previews.py` reads the bodies the requested page uses. The views render the `World` they make. The
terminal's list of sessions comes in from the server (`ask.Ask.listed`); with none, a board of
example tasks takes each session from Lem's acts alone (`sessions.from_acts`), and any other
board says that the sessions are not known.
"""

from dataclasses import replace
from typing import TYPE_CHECKING

from lem.app.owner import cards, releases
from lem.app.sessions import log
from lem.board.views import (
    branch,
    folder,
    inbox_read,
    looked,
    previews,
    sessions,
    world,
)
from lem.board.views.backlog import read as shelf
from lem.settings import places as settings_places
from lem.settings.load import team_of
from lem.store import owner, places, survey

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.ask import Ask
    from lem.records.record import Record

DEMO = "demo"
WORKTREES = ".lem/worktrees"
UNKNOWN = "the task sessions are not known: the server has not asked the terminal yet"


def gather(checkout: Path, ask: Ask, read: survey.Survey | None = None) -> world.World:
    """The workspace of the main checkout `checkout` as the views read it."""
    state = checkout / places.STATE
    demo = (state / DEMO).is_file()
    presence = owner.read(ask.home)
    records, unread = records_of(state, read)
    return world.World(
        viewer=ask.viewer,
        clock=ask.clock,
        version=ask.version,
        place=place_of(checkout, ask.place) if ask.kept is None else ask.place,
        tasks=tuple(
            looked.alone(
                seen_of(
                    checkout, record, ask, branch_of(checkout, record, ask), demo=demo
                ),
                presence,
            )
            for record in records
        ),
        unknown=None if demo or ask.listed is not None else UNKNOWN,
        presence=presence,
        backlog=shelf.read(checkout, ask.place, ask.ledger, ask.clock.now),
        inbox=inbox_read.read(state),
        forge=looked.forge_of(state, records),
        demo=demo,
        problems=unread,
        unread=unread,
    )


def records_of(
    state: Path, read: survey.Survey | None
) -> tuple[tuple[Record, ...], tuple[str, ...]]:
    """The records of the state folder `state` that read (`read`, or read now), each with its
    stops, and the line the board shows for each record that does not read."""
    read = survey.records(state) if read is None else read
    return releases.with_stops(read.readable), survey.warnings(state, read.unread)


def place_of(checkout: Path, place: world.Place) -> world.Place:
    """The board's place with the same branch history the landing reads; a page drawn from the
    board server's kept board takes it from the kept settings instead."""
    if not (checkout / settings_places.TEAM).is_file():
        return place
    return replace(place, history=team_of(checkout).branch.history)


def seen_of(
    checkout: Path, record: Record, ask: Ask, branched: branch.Branched, *, demo: bool
) -> world.Seen:
    """One task, what lies beside its record, and its branch's facts `branched`."""
    worktree = checkout / WORKTREES / record.task.slug
    where = places.task_folder(checkout / places.STATE, record.task.slug)
    acts = log.read(where)
    session = cards.in_session(
        where, record, sessions.of(record, acts, ask.listed, demo=demo)
    )
    files = folder.files_of(where)
    return previews.read(
        world.Seen(
            record=record,
            basis=ask.bases.for_task(record),
            acts=acts,
            files=files,
            plan_file=folder.plan_of(worktree, record.task.plan),
            stats=folder.stats_of(where, files),
            head=branched.head,
            filed=branched.filed,
            unread_tip=branched.unread,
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
