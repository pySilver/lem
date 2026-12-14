"""A duty of the board server: the wake of a session whose hand-over after an update the wait for
the plan limit refused, once the wait ends (the plan
hooks-hold-after-the-keg-of-the-old-release-is-gone, decision 12; decision 12's own undo in the
plan plan-limit-waits-and-wakes-in-place).

A session whose plugin folder an update removed hands its task over with the why `update`, which
the wait refuses; the refusal is on record in Lem's home (`store/limit_handovers.py`), and the
session stops. Its newest turn is that refusal and no 429, so no try of the wait wakes it. Once
the record of the wait lists no pane (`store/plan_limit.py`, which the step of the wait wrote
before this tick's duties), each such hand-over of this workspace whose session still carries
its task and lives gets the line `lem: SLUG update`, as mail to the pane of the session that its
open names (`seen.side_of`), and its agent takes the steps of the hand-over again. The hand-over
leaves the record as soon as the line went out, so it is sent once, also after the server starts
again; a wake on record goes beside it, which the reader of a release before this one skips. A
hand-over whose session no longer carries the task or is gone, or that a later wake or open of
the why `update` answered, leaves the record with no line. A session lives by the program in its
pane in any open window of this Mac's own sessions, as the wait itself looks
(`limit_look.everywhere`, `limit_look.carries`), so a session in a second window is woken too. A
send agterm refuses waits the retry's wait (`memory.RETRY`), with a line in the server's log.
While the terminal cannot say which sessions live in every window, the record stays as it is,
and the duty says so as every duty that reads the sessions does (`seen.Unlisted`).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import limit_hold, limit_look, log, seen
from lem.app.sessions.acts import Wake
from lem.board.duties import wakes
from lem.kernel.errors import Fault, Refusal
from lem.store import limit_handovers, plan_limit

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.acts import Open, WakeWhy
    from lem.board.duties.context import Duty

WHY: WakeWhy = "update"


def tick(duty: Duty) -> None:
    """Wake the session of each hand-over of this workspace that the wait refused, once the
    wait ends; refused, with the record as it is, when agterm gives no list of the sessions of
    every window."""
    home = limit_hold.home_of(duty.here)
    checkout = str(duty.checkout)
    held = [one for one in limit_handovers.read(home) if one.checkout == checkout]
    if not held or plan_limit.read(home).holds():
        return
    grounds = limit_look.everywhere((duty.here,))
    for one in held:
        answered(duty, home, one, grounds)


def answered(
    duty: Duty, home: Path, one: limit_handovers.Held, grounds: limit_look.Grounds
) -> None:
    """Send the session of the hand-over `one` its line, or take `one` off the record when
    nothing is left to wake."""
    slug = one.task
    if wakes.since(duty, slug, one.at, (WHY,)):
        limit_handovers.dropped(home, one)
        return
    newest = log.carrier(log.read(duty.here.folder(slug)))
    if newest is None or not log.same(newest.session, one.session):
        duty.say(
            f"{slug}: no `lem: {slug} {WHY}`, as the session {one.session} no longer carries it"
        )
        limit_handovers.dropped(home, one)
        return
    terminal = duty.here.ports.terminal
    if not limit_look.carries(terminal, grounds, newest, duty.now):
        duty.say(
            f"{slug}: no `lem: {slug} {WHY}`, as the session {one.session} is gone"
        )
        limit_handovers.dropped(home, one)
        return
    sent(duty, home, one, newest)


def sent(duty: Duty, home: Path, one: limit_handovers.Held, newest: Open) -> None:
    """The line to the session `newest`, then the hand-over off the record, then the wake on
    record; a send agterm refuses waits the retry's wait."""
    slug = one.task
    key = ("wake", slug, WHY)
    if not duty.kept.due(key, duty.now):
        return
    line = f"lem: {slug} {WHY}"
    terminal = duty.here.ports.terminal
    try:
        terminal.tell(newest.session, line, seen.side_of(terminal, newest))
    except (Fault, Refusal) as error:
        duty.kept.ended(key, duty.now, ran=False)
        duty.say(
            f"{slug}: `{line}` did not reach the session {newest.session}: {error}"
        )
        return
    duty.kept.ended(key, duty.now, ran=True)
    limit_handovers.dropped(home, one)
    log.append(duty.here.folder(slug), woken(duty, one, newest))
    duty.say(f"{slug}: the session {newest.session} got `{line}`")


def woken(duty: Duty, one: limit_handovers.Held, newest: Open) -> Wake:
    """The wake on record of the session `newest` for the hand-over `one`, never before the
    hand-over's own moment."""
    at = max(duty.now, one.at)
    return Wake(at=at, session=newest.session, why=WHY)
