"""What the version guard of `lem` says to a task's session (`lem.__main__`): the phase the task
is in, and whether this session still carries it or handed it over already.

Read only when the guard refuses, from the folder the command starts in and the task's own files:
its record and its sessions' acts (`session-acts.jsonl`), where a hand-over put the open of the
fresh session. A session that Lem opened for the task, whose task's newest session is another, has
handed it over. A record that this release cannot read (`record-unread`) gives the phase of the
newest open in the session log, as the hand-over takes it (`handing.py`), and says so, since
`lem task show` then refuses. Nothing else that does not read gives None, and the guard says the
steps without it.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, opening_unread
from lem.app.sessions.acts import Act, Open
from lem.app.sessions.here import WORKTREES
from lem.app.sessions.phase import ENDED, Phase, phase_or_none
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.store import places, tasks, unread

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


class Seen(Frozen, frozen=True, kw_only=True):
    """The task's phase now, the session that carries it when the caller's pane handed it
    over already, whether the task ended and its cleanup ran (by its session or by the
    board's server), which leaves nothing for any session of it, and whether its record does
    not read in this release."""

    phase: Phase | None = None
    carried_by: str | None = None
    done: bool = False
    unread: bool = False


def seen(start: Path, slug: str, pane: str | None) -> Seen | None:
    """What the guard says to the pane `pane` of the task `slug`; None when the task's files
    do not read from `start`."""
    try:
        found = facts(start, slug)
    except Refusal, OSError:
        return None
    phase, acts, done, unread_now = found
    return Seen(
        phase=phase, carried_by=carrier(acts, pane), done=done, unread=unread_now
    )


type Facts = tuple[Phase | None, tuple[Act, ...], bool, bool]


def facts(start: Path, slug: str) -> Facts:
    """The phase of the task `slug` now, its sessions' acts, whether it ended with its
    cleanup run, and whether its record does not read, read from `start`."""
    where = places.workspace(start)
    folder = places.task_folder(where.state, slug)
    try:
        record = tasks.read(where.state, slug)
    except Refusal as refusal:
        if refusal.code != unread.CODE:
            raise
        return opening_unread.logged_phase(folder), log.read(folder), False, True
    worktree = (where.checkout / WORKTREES / slug / ".git").exists()
    phase = phase_or_none(record.task, worktree=worktree)
    return phase, log.read(folder), done(record), False


def done(record: Record) -> bool:
    """Whether the task ended and its cleanup ran, by its session or by the board's server."""
    landing = record.landing
    ended = record.task.status in ENDED
    return ended and landing is not None and landing.phase == "ended"


def carrier(acts: tuple[Act, ...], pane: str | None) -> str | None:
    """The session that carries the task (`log.carrier`), by its name and id, when Lem opened
    the pane `pane` for the task and opened that newer one after it; None while the pane
    carries the task, or when none does."""
    newest = log.carrier(acts)
    if newest is None or log.same(newest.session, pane):
        return None
    opened = (act.session for act in acts if isinstance(act, Open))
    mine = any(log.same(session, pane) for session in opened)
    return f"`{newest.name}` ({newest.session})" if mine else None
