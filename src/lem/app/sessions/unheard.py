"""Whether the newest wake of a live session went unanswered, and how (`session.unheard_of` on
`main`).

A wake older than UNANSWERED_AFTER is unanswered when its line still waits in the mailbox of the
session's pane its open names (`waits`), or when the session's signs read and show no turn since the
wake: `runs` while its newest turn or a shell command of it runs (Claude Code queues a line that
comes during a turn), `taken` when neither does (a parked Claude Code process takes the line out of
its mailbox with no turn, merge-leaves-board-lock, 2026-11-22). A turn in the same second as the
wake counts as after it. The guard's own status message is never one: the guard ends its wait with
the restart or the stop. The pane is the one the list's read placed (`seen.side_in`); a mailbox of
a pane it could not place is not read.
"""

from typing import TYPE_CHECKING, Literal

from lem.app.sessions import log
from lem.app.sessions.acts import Wake
from lem.app.sessions.seen import side_in
from lem.ports.terminal import LEFT
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.app.sessions.signs import Read
    from lem.ports.terminal import Pane

# After how long a wake that no turn followed is unanswered: 10 minutes, a guess
# (`session.UNANSWERED_AFTER` on `main`).
UNANSWERED_AFTER = 600


class Unheard(Frozen, frozen=True, kw_only=True):
    """The wake's why, and what became of its line."""

    why: str
    line: Literal["waits", "runs", "taken"]


def unheard_of(
    here: Here, slug: str, seen: Pane, signs: Read, now: datetime
) -> Unheard | None:
    """How the newest wake of the session went unanswered, or None; None while its newest turn
    is the plan limit, since a wake waits with the session until the limit ends. The plan
    limit's own line, `lem: SLUG limit`, is no wake: its act is `tried`, which `newest_wake`
    does not read. `seen` is the session as the list's read of the terminal gave it, so that
    the read of its mailbox reads no tree again."""
    session = seen.id
    if signs.limit is not None:
        return None
    wake = newest_wake(here, slug, session)
    if wake is None or wake.why == "status":
        return None
    if (now - wake.at).total_seconds() < UNANSWERED_AFTER:
        return None
    if waits(here, slug, seen, wake):
        return Unheard(why=wake.why, line="waits")
    return taken(wake, signs)


def waits(here: Here, slug: str, seen: Pane, wake: Wake) -> bool:
    """Whether the line of `wake` still waits in the mailbox of the pane of the session `seen`
    that its open's agent runs in, as the list's read placed it; False for a pane it could not
    place."""
    opened = log.open_of(log.kept(here.folder(slug)), seen.id)
    side = LEFT if opened is None else side_in(seen, opened)
    if side is None:
        return False
    line = f"lem: {slug} {wake.why}"
    return here.ports.terminal.waiting(seen.id, line, side, seen=seen)


def taken(wake: Wake, signs: Read) -> Unheard | None:
    """The wake's line taken with no turn since, when the signs read and say so."""
    answered = signs.sign is not None and signs.sign >= wake.at
    if not signs.signs or answered:
        return None
    busy = signs.turn == "runs" or signs.shell
    return Unheard(why=wake.why, line="runs" if busy else "taken")


def newest_wake(here: Here, slug: str, session: str) -> Wake | None:
    """The newest wake Lem sent to the session."""
    acts = log.of_session(log.kept(here.folder(slug)), session)
    wakes = [act for act in acts if isinstance(act, Wake)]
    return wakes[-1] if wakes else None
