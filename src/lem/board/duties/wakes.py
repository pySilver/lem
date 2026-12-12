"""A wake the server owes a task's session, sent once: whether a session of the task was woken
or opened since a moment, and the wake itself, which `lem session wake` makes (`waking.wake`),
with its failure kept so that it waits `memory.RETRY` (`serve.run_duties` on `main`).

The server never types into a session, never selects one and never closes one: a wake is a
pane message, and with no live session it opens one with no focus. A wake that would open a
session while a task's session waits for the plan limit is refused by the open
(`app/sessions/limit_hold.py`), and waits for a later tick with no line in the server's log and
no retry's wait.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, seen, signs, waking
from lem.app.sessions.acts import Close, Open, Wake
from lem.kernel.errors import Fault, Refusal
from lem.ports.terminal import Unreadable

if TYPE_CHECKING:
    from collections.abc import Collection
    from datetime import datetime

    from lem.app.sessions.acts import Act, WakeWhy
    from lem.board.duties.context import Duty

# The problem of the board that the look at the sessions leaves.
SESSIONS = "sessions"
# The code of the refusal of an open while a session waits for the plan limit
# (`limit_hold.CODE`).
HELD = "plan-limit"


def known(duty: Duty) -> bool:
    """Whether the terminal says which sessions live now; while it cannot, the board shows
    why, and no duty that reads the sessions acts."""
    panes = duty.here.ports.terminal.sessions()
    if isinstance(panes, Unreadable):
        return unknown(duty, panes.why)
    duty.kept.problems.pop(SESSIONS, None)
    return True


def shown(duty: Duty) -> seen.Seen | None:
    """The terminal's sessions and their programs now, from one read, for a duty that judges
    every task of its tick from it (the guard): None while the terminal cannot say, with the
    board's problem that `known` shows. The read is the duty's own, for this tick alone, so
    that a failed read in one duty costs no other duty its act."""
    try:
        found = seen.look(duty.here)
    except seen.Unlisted as unlisted:
        unknown(duty, unlisted.said)
        return None
    duty.kept.problems.pop(SESSIONS, None)
    return found


def unknown(duty: Duty, said: str) -> bool:
    """Show on the board that agterm's sessions could not be read, in its words `said`; no
    duty that reads the sessions acts on them."""
    why = f"agterm's sessions could not be read: {said}"
    duty.kept.problems[SESSIONS] = (
        f"the board's look at the task sessions failed: {why}"
    )
    return False


def since(
    duty: Duty,
    slug: str,
    moment: datetime,
    whys: Collection[str] = (),
    *,
    unclosed: bool = False,
) -> bool:
    """Whether a session of the task was woken or opened at `moment` or after, for one of
    `whys` when they are named; with `unclosed`, a wake that a close of the woken session
    follows on record counts not, as the session it reached let the task go. A wake for a
    record written after the tick began is on record at the record's moment (an aim with
    `since`, `waking.Aim.at`), so it counts here at the next tick."""
    acts = log.read(duty.here.folder(slug))
    reached = [
        act
        for at, act in enumerate(acts)
        if isinstance(act, Open)
        or (isinstance(act, Wake) and not (unclosed and closed_after(acts, at)))
    ]
    later = [act for act in reached if act.at >= moment]
    return any(not whys or act.why in whys for act in later)


def closed_after(acts: tuple[Act, ...], at: int) -> bool:
    """Whether a close of the session the act at `at` names follows it on record."""
    session = acts[at].session
    return any(
        isinstance(act, Close) and log.same(act.session, session)
        for act in acts[at + 1 :]
    )


def for_head(duty: Duty, slug: str, why: WakeWhy, head: str) -> bool:
    """Whether a wake for `why` of the task's session named the commit `head`."""
    acts = log.read(duty.here.folder(slug))
    named = {(act.why, act.head) for act in acts if isinstance(act, Wake)}
    return (why, head) in named


def for_base(duty: Duty, slug: str, aim: waking.Aim) -> bool:
    """Whether a wake of the task's session for `aim` named its head and its base, which the
    session's acts keep, so that a server that starts again sends no second wake; only a wake
    at the aim's `since` or after counts when it names one."""
    acts = log.read(duty.here.folder(slug))
    since = aim.since
    woken = (
        act
        for act in acts
        if isinstance(act, Wake) and (since is None or act.at >= since)
    )
    named = {(act.why, act.head, act.base) for act in woken}
    return (aim.why, aim.head, aim.base) in named


def turning(duty: Duty, slug: str) -> bool:
    """Whether a turn of the session that carries the task runs now, by its signs as `lem
    session list` reads them: the terminal's sessions, then the task's own transcripts of that
    session (`signs.read_signs`). False with no session that carries the task, and while the
    terminal or the signs cannot say, so that a wake held for a turn never rests on signs Lem
    cannot read. The merge duty asks it only of a task whose wake is owed and not on record."""
    here = duty.here
    opened = log.carrier(log.kept(here.folder(slug)))
    if opened is None:
        return False
    try:
        shown = seen.look(here)
    except seen.Unlisted:
        return False
    if shown.carries(opened, duty.now) is None:
        return False
    read = signs.read_signs(here, slug, opened.session)
    return read.signs and read.turn == "runs"


def after_end(duty: Duty, slug: str) -> bool:
    """Whether a session got the wake for this task's one end or opened after it, by its acts
    as kept while their file stays (`log.kept`): a wake appends to the file, which moves its
    stamp, so a wake on record since the last read is read. The conflict duty asks it of every
    ended task at each tick."""
    reached = log.kept(duty.here.folder(slug))
    session_acts = (act for act in reached if isinstance(act, Open | Wake))
    return any(act.after_end for act in session_acts)


def woken(
    duty: Duty,
    slug: str,
    why: WakeWhy,
    head: str | None = None,
    base: str | None = None,
) -> bool:
    """Wake the task's session for `why` unless that wake failed within the retry's wait; the
    wake's line, or why it failed, goes to the server's log."""
    return aimed(duty, slug, waking.Aim(why=why, head=head, base=base))


def aimed(
    duty: Duty, slug: str, aim: waking.Aim, *, problem: str | None = None
) -> bool:
    """Wake the task's session for `aim`, whole with its `since`, as `woken` says: the wake
    of a record (a refusal, a proposal, a wait in the queue) names the record's moment as its
    `since`, so that its acts are never before the record. When `problem` names a board problem,
    keep the actual refusal there until a wake succeeds. An open that the wait for the plan
    limit holds is no failure: the wake comes at a later tick."""
    why = aim.why
    key = ("wake", slug, why)
    if not duty.kept.due(key, duty.now):
        return False
    try:
        said = waking.sent(duty.here, slug, aim, duty.now).say
    except (Refusal, Fault) as error:
        if held(error):
            return False
        duty.kept.ended(key, duty.now, ran=False)
        if problem is None:
            duty.say(f"lem session wake {slug} --why {why} failed: {error}")
        else:
            duty.show(problem, f"the board could not start {slug} because {error}")
        return False
    duty.kept.ended(key, duty.now, ran=True)
    if problem is not None:
        duty.kept.problems.pop(problem, None)
    duty.say(f"lem session wake {slug} --why {why}: {said}")
    return True


def held(error: Refusal | Fault) -> bool:
    """Whether the error is the refusal of an open while a session waits for the plan
    limit."""
    return isinstance(error, Refusal) and error.code == HELD
