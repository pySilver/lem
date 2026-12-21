"""The board server's step of the wait for the plan limit, once at each tick before the duties of
every workspace (`board/duties/runner.py`), so that the queue, the wakes and the guard of the
same tick read the record it just wrote. It reads the record (`store/plan_limit.py`), looks at
the panes of every workspace on the list (`limit_look`), reads the newest reply of a waiting
model in any transcript of the Mac after the newest try or else the newest 429
(`claude_projects.newest_reply`), takes the rule's panes (`model/owner/limit_tries.py`), and
writes the record before any line. Just before each line it looks at the pane once more (still
the session that carries its task, still at its 429), writes the act `tried` of the task's
session acts and the pane's try into the record, and only then sends; so a send agterm refuses
is still a try on record, whose next try comes after the wait's time, and the server's log
keeps agterm's words. A pane whose line of an earlier try still waits in its mailbox gets no
second line, and its try stays on record. A line of a try that worked takes its pane off the
record once it went out, so in a burst a pane whose send fails costs only itself. The pane of the
line and of its mailbox comes from the step's one look at the sessions (`limit_look.Space.shown`).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.adapters import claude_projects
from lem.app.sessions import limit_look, log
from lem.app.sessions.acts import Tried
from lem.kernel.errors import Fault, Refusal
from lem.model.owner import limit_record, limit_tries
from lem.store import plan_limit

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.ports.terminal import Side


@dataclass(frozen=True, kw_only=True, slots=True)
class Ground:
    """What one step works with: Lem's home folder, each workspace of the list with its ports
    bound, the checkouts of the list whose ports did not bind, Claude Code's own folder, the
    moment, and the server's log."""

    home: Path
    heres: tuple[Here, ...]
    kept: frozenset[str]
    claude: Path
    now: datetime
    say: Callable[[str], None]


def stepped(ground: Ground) -> plan_limit.Wait:
    """One step of the wait; the record as it stands after it."""
    sight, planned = planned_of(ground)
    wait = planned.wait
    for pane in planned.tries:
        wait = sent(ground, sight, wait, pane, burst=planned.burst)
    return wait


def planned_of(ground: Ground) -> tuple[limit_look.Sight, limit_tries.Planned]:
    """The look, and the rule's tries at it, with the record before any line written."""
    before = plan_limit.read(ground.home)
    sight = limit_look.look(ground.heres, before, ground.kept, ground.now)
    done = limit_tries.merged(before, sight.looked, ground.now)
    planned = limit_tries.planned(done, sight.looked, replied(ground, done), ground.now)
    if before.holds() or planned.wait.holds():
        plan_limit.write(ground.home, planned.wait)
    return sight, planned


def replied(ground: Ground, done: limit_tries.Merged) -> limit_tries.Replied | None:
    """The newest reply of a waiting model after the newest try, or else the newest 429; none
    while no pane waits, or when Claude Code's folder does not list."""
    since = done.since()
    if since is None:
        return None
    found = claude_projects.newest_reply(ground.claude, done.models(), since)
    if found is None:
        return None
    return limit_tries.Replied(at=found.at, model=found.model)


def sent(
    ground: Ground,
    sight: limit_look.Sight,
    wait: plan_limit.Wait,
    pane: plan_limit.Waiting,
    *,
    burst: bool,
) -> plan_limit.Wait:
    """The try of `pane`: the look once more, its act, its record, then its line; the record
    as it stands after it."""
    space = sight.spaces.get(pane.checkout)
    if space is None or not space.still(pane):
        ground.say(
            f"{pane.task}: no line, as the session {pane.session} no longer carries it "
            "or is no longer at the plan limit"
        )
        return wait
    folder = space.here.folder(pane.task)
    try:
        log.append(folder, tried_act(pane, ground.now))
    except Refusal as refusal:
        ground.say(f"{pane.task}: no try, as its acts could not be written: {refusal}")
        return wait
    wait = limit_record.tried(wait, pane, ground.now)
    plan_limit.write(ground.home, wait)
    if not delivered(ground, space, pane) or not burst:
        return wait
    wait = limit_record.left(wait, pane, ground.now)
    plan_limit.write(ground.home, wait)
    return wait


def tried_act(pane: plan_limit.Waiting, now: datetime) -> Tried:
    """The act on record of a try of `pane` at `now`."""
    return Tried(at=now, session=pane.session, limit=pane.limit)


def delivered(
    ground: Ground, space: limit_look.Space, pane: plan_limit.Waiting
) -> bool:
    """Send the pane its line, in the pane of its session that its agent runs in now as the
    step's look placed it, unless the line of an earlier try still waits in that pane's
    mailbox; whether it went out. agterm's refusal is a line of the server's log."""
    line = limit_record.line_of(pane)
    placed = placed_of(space, pane)
    if placed is None:
        ground.say(
            f"{pane.task}: no line, as the look placed no pane of {pane.session}"
        )
        return False
    side, to = placed
    try:
        waits = space.here.ports.terminal.waiting(
            pane.session, line, side, seen=space.shown.pane(pane.session)
        )
    except (Fault, Refusal) as error:
        return refused(ground, pane, line, error)
    if waits:
        ground.say(
            f"{pane.task}: no second line, as `{line}` of an earlier try still waits "
            f"in the mailbox of the session {pane.session}"
        )
        return False
    try:
        space.here.ports.terminal.tell_pane(to, line)
    except (Fault, Refusal) as error:
        return refused(ground, pane, line, error)
    ground.say(f"{pane.task}: the session {pane.session} got `{line}`")
    return True


def placed_of(
    space: limit_look.Space, pane: plan_limit.Waiting
) -> tuple[Side, str] | None:
    """The side of the session of `pane` that its task's agent runs in now, and the pane a
    line to it goes to (`Seen.to`), as the step's look placed them; None when it placed none."""
    carrier = log.carrier(log.read(space.here.folder(pane.task)))
    side = space.shown.side(carrier)
    to = space.shown.to(carrier)
    return None if side is None or to is None else (side, to)


def refused(
    ground: Ground, pane: plan_limit.Waiting, line: str, error: Exception
) -> bool:
    """Say in the server's log that agterm did not take the line; it went out: never."""
    ground.say(
        f"{pane.task}: `{line}` did not reach the session {pane.session}: {error}"
    )
    return False
