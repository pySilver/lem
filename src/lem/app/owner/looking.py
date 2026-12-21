"""The look at a workspace that the list of what waits reads (`project.waiting_model` on `main`):
every task's record, the tasks' newest sessions as the terminal shows them, the guard's stops
that stand, the worktrees there, the server's last look at the forge, and the lines of an open
that wait for the owner with no task (`line_looks.py`).

The terminal is asked once for the tasks, and only when a task has a session on record. When it
cannot say, no task can show as one with no session, and the look says why. The lines take a
read of every window of their own, and only when a line is on record (`line_looks.looked`); the
Inbox's look (`current`) reads no line, as no row of a line goes to the Inbox.
"""

from typing import TYPE_CHECKING

from msgspec import structs

from lem.app.owner import (
    forge,
    line_looks,
    merge_bases,
    merge_look,
    read_order,
    sessions,
)
from lem.model.owner import looks as owner_looks
from lem.records.base import Frozen
from lem.store import survey

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.settings.team import Branch


class Looked(Frozen, frozen=True, kw_only=True):
    """The workspace's tasks as the list reads them, why the sessions are not known (None when
    they are), the forge's last look, what the survey omitted, and the lines of an open that
    wait, oldest first, with a warning for each line's file that does not read."""

    looks: owner_looks.Looks
    unknown: str | None = None
    forge: forge.Look
    unread: tuple[str, ...] = ()
    lines: tuple[line_looks.LineWaits, ...] = ()
    lines_unread: tuple[str, ...] = ()

    def lined(self, waits: line_looks.Lines) -> Looked:
        """This look with the lines of an open `waits`."""
        return structs.replace(self, lines=waits.waiting, lines_unread=waits.unread)

    def require_complete(self) -> None:
        """Refuse to act when an incomplete look could hide work."""
        survey.require_complete(self.unread)


def looked(
    here: Here,
    now: datetime,
    branch: Branch | None = None,
    *,
    own_land: bool = False,
    demo: bool = False,
) -> Looked:
    """The look at the workspace of `here` now, with the branch settings and `own_land` of
    `settings.load.Loaded`, and the lines of an open that wait, none in a workspace of example
    tasks."""
    read = survey.records(here.where.state)
    bases = merge_bases.gathered(here, branch, read.readable, own_land=own_land)
    found = looked_with(here, now, read, bases, demo=demo)
    return found if demo else found.lined(line_looks.looked(here))


def current(here: Here, now: datetime, read: survey.Survey | None = None) -> Looked:
    """The look at the workspace of `here` now, for a reader that has not read the settings:
    who merges is read once, as the board's server reads it, and only when a task is open
    (`merge_look.bases_of`). The records are `read`, a survey the caller made now, else read
    here."""
    if read is None:
        read = survey.records(here.where.state)
    bases = merge_look.bases_of(here, read.readable)
    return looked_with(here, now, read, bases)


def looked_with(
    here: Here,
    now: datetime,
    read: survey.Survey,
    bases: merge_bases.Bases,
    *,
    demo: bool = False,
) -> Looked:
    """The look at the workspace of `here` now, from the records the survey `read` and their
    merge `bases`, with the terminal's sessions."""
    shown, unknown = sessions.sessions_of(here, now, read.readable, demo=demo)
    said = (shown if unknown is None else None, unknown, now)
    return looked_from(here, read, said, bases, demo=demo)


def looked_from(
    here: Here,
    read: survey.Survey,
    said: tuple[sessions.Listed | None, str | None, datetime],
    bases: merge_bases.Bases,
    *,
    demo: bool = False,
) -> Looked:
    """The look at the workspace of `here` from facts already read: its records, the
    terminal's sessions by task with why they are not known and the moment of that read
    (`said`), and the merge bases."""
    shown, unknown, now = said
    seen = forge.read(here.where.state)
    looks = tuple(
        look_of(
            here,
            record,
            sessions.for_record(here, record, shown, now, demo=demo),
            seen,
            bases.for_task(record),
        )
        for record in read.readable
    )
    return Looked(
        looks=looks,
        unknown=unknown,
        forge=seen,
        unread=survey.warnings(here.where.state, read.unread),
    )


def look_of(
    here: Here,
    record: Record,
    session: owner_looks.Session | None,
    seen: forge.Look,
    basis: owner_looks.MergeBasis,
) -> owner_looks.Look:
    """One task as the list reads it."""
    slug = record.task.slug
    return owner_looks.Look(
        record=record,
        session=session,
        stop=sessions.stop_of(here, record, session),
        worktree=here.worktree(slug) is not None,
        conflict=forge.conflicts(seen, record),
        turned=sessions.turned(here, record),
        basis=basis,
        read_after_refusal=read_order.after_refusal(record, basis.tree),
    )
