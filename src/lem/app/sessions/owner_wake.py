"""The wake of a task's live session for the owner's word, `lem: SLUG owner`, which "go alone",
"with me" and the sweep of "busy" send (`app/tasks/alone_acts.py`, `woken`).

A wake that the terminal does not take (agterm gives no answer, or no list of its sessions) stops
no take of his words, which goes on to the next task and the next word: it goes on record as a
`Missed` act of the task's sessions, with the terminal's words, and the board's server sends it
again (`board/duties/missed.py`; `docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task
3). The wake or the open of his "go alone" on a task that waits at its plan puts its miss on
record the same way, and an open the terminal refused too (`app/tasks/alone_wake.py`,
`stranded`).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, seen, waking
from lem.app.sessions.acts import Missed
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.acts import WakeWhy
    from lem.app.sessions.here import Here

WHY: WakeWhy = "owner"


def woken(here: Here, slug: str, now: datetime) -> tuple[bool, str | None]:
    """Wake the task's live session with `lem: SLUG owner`, unless the word was said in it:
    whether it got the line, and the terminal's words when it did not take the wake, which goes
    on record as `Missed` and is no wake."""
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is None or log.same(newest.session, here.caller):
        return False, None
    try:
        woke = waking.carried(here, slug, now) and (
            waking.wake(here, slug, WHY, None, now).woke
        )
    except (Unanswered, seen.Unlisted) as error:
        missed(here, slug, newest.session, error, now)
        return False, str(error)
    return woke, None


def missed(
    here: Here, slug: str, session: str, error: Exception, now: datetime
) -> None:
    """Put the wake of the session `session` for the owner's word that the terminal did not
    take on record as `Missed`, with the terminal's words, for the board's server to send
    again."""
    log.append(
        here.folder(slug),
        Missed(at=now, session=session, why=WHY, said=str(error)),
    )
