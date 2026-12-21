"""`lem session close`: close a task's session in the command's window, then put the close on
record once it took effect: agterm's undoable close keeps the shell through its grace, so a session
that closes itself still writes it. Never a session the owner has selected: refused, or with
`when_unselected` waited for until he has left it, with nothing on record. Never a session the
terminal gives no selected mark for (`seen.Unmarked`). A session in another window of this Mac
stays open with nothing on record (`kept`); one in no window is put on record, not closed by Lem.
A close that waits ends with no close and no record when the session is woken while it waits (a
queued task's `lem: SLUG queue`). A close for a handoff is refused, before any record, while no
session of the task opened after the one it closes and the task does not wait in the queue: a
refused `lem session next` would leave the task with nobody on it (`taken_on.py`). The owner's
own session, which a here open (`acts.HERE`) took for a task's shape, is never closed and never
waited for: its close is put on record at once, whatever its `why` and `when_unselected`, the
terminal keeps it, the outcome says it stays (`kept`), and the file of Lem's home that let the
hooks look for the task (`here/AGTERM_SESSION_ID`) goes."""

from typing import TYPE_CHECKING, Literal

from lem.app.sessions import log, seen, taken_on
from lem.app.sessions.acts import Act, Close, Open, Wake
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here

type Why = Literal["handoff", "ended", "owner"]
# The folder of Lem's home that holds an empty file named by the agterm id of each session that
# shapes a task here, which `lem session open SLUG --why here` writes.
HERE_FILES = "here"


class Closing(Frozen, frozen=True, kw_only=True):
    """The close asked for: the task, the session (else its newest), why, whether to wait
    until the owner left it, and the seconds between two looks."""

    slug: str
    session: str | None = None
    why: Why
    when_unselected: bool = False
    every: float

    def outcome(
        self, session: str, *, closed: bool, woken: bool = False, kept: bool = False
    ) -> Closed:
        """The close's outcome for `session`."""
        return Closed(
            task=self.slug,
            session=session,
            why=self.why,
            closed=closed,
            woken=woken,
            kept=kept,
        )

    def refuse_or_wait(
        self, session: str, name: str, pause: Callable[[float], None]
    ) -> None:
        """Refuse a close of the session the owner looks at, or wait one look when it
        waits."""
        if not self.when_unselected:
            raise Refusal(
                "selected",
                f"the owner has the session {name} selected, and Lem never closes a "
                "session he looks at",
                f"lem session close {self.slug} --session {session} --why {self.why} "
                "--when-unselected closes it once he left it",
            )
        pause(self.every)


class Closed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The session, why, whether Lem closed it (false: the terminal had it no more, it was
    woken, it is the owner's own, or it runs in another window), whether a wake kept it open,
    and whether it stays open as the owner's own or in another window of this Mac (`kept`)."""

    task: str
    session: str
    why: Why
    closed: bool
    woken: bool = False
    kept: bool = False


def close_session(
    here: Here,
    closing: Closing,
    pause: Callable[[float], None],
    clock: Callable[[], datetime],
) -> Closed:
    """Close the task's session once nobody looks at it, and put the close on record once it
    took effect."""
    folder = here.folder(closing.slug)
    acts = log.read(folder)
    session = chosen(closing, acts)
    if closing.why == "handoff":
        taken_on.checked(here, closing.slug, acts, session)
    if log.opened_here(acts, session):
        return released(here, closing, session, clock)
    wakes = woken(folder, session)
    outcome = None
    while outcome is None:
        if closing.when_unselected and woken(folder, session) > wakes:
            return closing.outcome(session, closed=False, woken=True)
        outcome = once(here, closing, session, pause, clock)
    return outcome


def once(
    here: Here,
    closing: Closing,
    session: str,
    pause: Callable[[float], None],
    clock: Callable[[], datetime],
) -> Closed | None:
    """One look at the command's window and, when nobody looks at the session, its close, on
    record once the window lists it no more: the outcome, or None while the close waits."""
    listed = seen.listed(here).get(session.upper())
    pane = seen.marked(listed, session)
    if pane is None:
        return unlisted(here, closing, session, clock)
    if pane.selected:
        closing.refuse_or_wait(session, pane.name, pause)
        return None
    here.ports.terminal.close(session, when_unselected=True)
    if session.upper() in seen.listed(here):
        return None
    noted(here.folder(closing.slug), session, closing.why, clock)
    return closing.outcome(session, closed=True)


def unlisted(
    here: Here, closing: Closing, session: str, clock: Callable[[], datetime]
) -> Closed:
    """The close of a session the command's window does not list: kept with nothing on record
    while another window of this Mac lists it (`seen.look`), else on record, not closed."""
    if seen.look(here).pane(session) is not None:
        return closing.outcome(session, closed=False, kept=True)
    noted(here.folder(closing.slug), session, closing.why, clock)
    return closing.outcome(session, closed=False)


def released(
    here: Here, closing: Closing, session: str, clock: Callable[[], datetime]
) -> Closed:
    """Let the owner's own session go: its close on record, the terminal untouched, and the
    file of Lem's home for it removed."""
    noted(here.folder(closing.slug), session, closing.why, clock)
    if here.home is not None:
        unmarked(here.home / HERE_FILES, session)
    return closing.outcome(session, closed=False, kept=True)


def unmarked(folder: Path, session: str) -> None:
    """Remove the file named by the session's id from `folder`, in no regard to case."""
    try:
        named = [path for path in folder.iterdir() if log.same(path.name, session)]
    except FileNotFoundError:
        return
    for path in named:
        path.unlink(missing_ok=True)


def woken(folder: Path, session: str) -> int:
    """How many wakes of `session` are on record: counted, not timed, since a moment has
    whole seconds and a wake may come in the second the close started."""
    return sum(
        isinstance(act, Wake) for act in log.of_session(log.read(folder), session)
    )


def noted(folder: Path, session: str, why: Why, clock: Callable[[], datetime]) -> None:
    """Put the close of `session` on record, once."""
    acts = log.of_session(log.read(folder), session)
    if not any(isinstance(act, Close) for act in acts):
        log.append(folder, Close(at=clock(), session=session, why=why))


def chosen(closing: Closing, acts: tuple[Act, ...]) -> str:
    """The session to close: the one named, when Lem opened it for the task, else the task's
    newest."""
    slug = closing.slug
    opens = [act.session for act in acts if isinstance(act, Open)]
    named = closing.session
    mine = [one for one in opens if log.same(one, named)]
    if named is not None and not mine:
        raise Refusal(
            "not-the-tasks",
            f"{named} is no session of {slug}: Lem opened no such session for it",
            f"close a session under its own task, or leave out --session to close {slug}'s "
            "newest",
        )
    if not opens:
        raise Refusal(
            "no-session",
            f"no session of {slug} is on record: there is nothing to close",
            "close nothing: the task has no session that Lem opened",
        )
    return mine[0] if mine else opens[-1]
