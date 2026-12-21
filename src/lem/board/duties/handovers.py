"""Wake a session whose update hand-over the plan limit refused. Its last turn shows that refusal,
so a retry for a 429 would miss it.

Once the wait lists no pane, find the live carrier in any window on this Mac, and the pane of
its agent, in one look (`limit_look.everywhere`). Send `lem: SLUG update` once, to that pane,
record the wake and remove the hand-over so a restart sends no second line. Remove stale or
already answered entries without a wake.

If agterm cannot list every window, or the look cannot place the session's pane, keep the
record. Log a refused send and wait `memory.RETRY` before trying again.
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
    shown = limit_look.everywhere((duty.here,))
    for one in held:
        answered(duty, home, one, shown)


def answered(
    duty: Duty, home: Path, one: limit_handovers.Held, shown: seen.Seen
) -> None:
    """Send the session of the hand-over `one` its line, or take `one` off the record when
    nothing is left to wake."""
    slug = one.task
    if wakes.since(duty, slug, one.at, (WHY,)):
        limit_handovers.dropped(home, one)
        return
    acts = log.read(duty.here.folder(slug))
    newest = log.carrier(acts)
    if newest is None or not log.same(newest.session, one.session):
        duty.say(
            f"{slug}: no `lem: {slug} {WHY}`, as the session {one.session} no longer carries it"
        )
        limit_handovers.dropped(home, one)
        return
    found = shown.carried(newest, acts, duty.now)
    if isinstance(found, seen.Unplaced):
        waits(duty, slug, found)
        return
    to = shown.to(newest)
    if found is None or to is None:
        duty.say(
            f"{slug}: no `lem: {slug} {WHY}`, as the session {one.session} is gone"
        )
        limit_handovers.dropped(home, one)
        return
    sent(duty, home, one, (newest, to))


def waits(duty: Duty, slug: str, found: seen.Unplaced) -> None:
    """Say that the hand-over of the task `slug` waits, as the look lists its session but
    cannot place its pane (`found`)."""
    why = found.refused(slug).why
    duty.say(f"{slug}: no `lem: {slug} {WHY}` yet, as {why}")


def sent(
    duty: Duty, home: Path, one: limit_handovers.Held, reached: tuple[Open, str]
) -> None:
    """The line to the session of the open `reached` names, in the pane it names, then the
    hand-over off the record, then the wake on record; a send agterm refuses waits the
    retry's wait."""
    newest, to = reached
    slug = one.task
    key = ("wake", slug, WHY)
    if not duty.kept.due(key, duty.now):
        return
    line = f"lem: {slug} {WHY}"
    try:
        duty.here.ports.terminal.tell_pane(to, line)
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
