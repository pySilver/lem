"""The guard's steps as commands, each in the task's lock (`session.lock`), after one more look
(`guard_acts.refusal`): `lem session wake --why status`, `lem session stopped`, `lem session
worked` and `lem session open --why stopped`. A line goes to the pane that look placed
(`Looked.to`), in any open window of this Mac, and a rename only to a session of the command's
window."""

from typing import TYPE_CHECKING

from lem.app.sessions import guard_look, guard_stop, log, opening, renames
from lem.app.sessions.acts import Wake, Worked
from lem.app.sessions.guard_acts import Acted, refusal, refused
from lem.app.tasks import release
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.guard_rule import Step
    from lem.app.sessions.here import Here


def stepped(
    here: Here, slug: str, step: Step, named: str | None, now: datetime
) -> Acted:
    """Take the guard's `step` for the task when it is still due, in the task's lock."""
    folder = here.folder(slug)
    with locks.held(folder / opening.LOCK):
        release.checked(here.where.state, slug)
        looked = guard_look.looked(here, slug, now)
        why = refusal(looked, step, named, now)
        if why is not None or looked.session is None:
            return refused(slug, looked.session, why or "gone")
        return dict(STEPS)[step](here, slug, looked, now)


def status(here: Here, slug: str, looked: guard_look.Looked, now: datetime) -> Acted:
    """Send `lem: SLUG status` to the live session, marked when its signs do not read."""
    session = looked.session or ""
    here.ports.terminal.tell_pane(placed(looked), f"lem: {slug} status")
    unread = not looked.facts.read
    asked = Wake(at=now, session=session, why="status", unread=unread)
    log.reached(here.folder(slug), asked)
    say = (
        f"the session of {slug} got `lem: {slug} status`, which asks where the task stands "
        "and to go on with its next step"
    )
    return Acted(task=slug, session=session, acted=True, say=say)


def worked(here: Here, slug: str, looked: guard_look.Looked, now: datetime) -> Acted:
    """Put on record the turn the session took after an unread status message."""
    session = looked.session or ""
    turn = looked.facts.sign or now
    turned = Worked(at=now, session=session, turn=turn)
    log.append(here.folder(slug), turned)
    say = (
        f"the session of {slug} took a turn after the status message Lem sent while it could "
        "not read the session: no stop of the task waits for the owner"
    )
    return Acted(task=slug, session=session, acted=True, say=say)


def restart(here: Here, slug: str, looked: guard_look.Looked, now: datetime) -> Acted:
    """Open a fresh session beside the stopped one, tell the old one so, then name it `SLUG ·
    replaced` (but the owner's own); the fresh session is on record first, and what fails
    after it is said, never raised (`session.tell_replaced` on `main`)."""
    old = looked.session or ""
    made = opening.opened_held(here, slug, "stopped", old, now)
    problem = tell_replaced(here, slug, looked, now)
    say = (
        f"{slug} goes on in a fresh session `{made.name}`, phase {made.phase}, beside the old "
        f"one, {renamed_old(here, slug, old)}"
    )
    told = problem is None
    return Acted(
        task=slug,
        session=old,
        acted=True,
        opened=made.session,
        told=told,
        problem=problem,
        say=say,
    )


def renamed_old(here: Here, slug: str, old: str) -> str:
    """Name the old session `SLUG · replaced`, but the owner's own, in the command's window;
    what became of its name, also when agterm could not rename it there."""
    name = f"{slug} · replaced"
    try:
        renamed = renames.renamed(here, slug, old, name)
    except Unanswered as unanswered:
        return f"which keeps its name, as agterm did not rename it: {unanswered}"
    if not renamed:
        return "the owner's own session, which keeps its name"
    return f"which is named `{name}`"


def tell_replaced(
    here: Here, slug: str, looked: guard_look.Looked, now: datetime
) -> str | None:
    """Send the old session `lem: SLUG replaced` in the pane the look placed, put on record as
    its wake; what the terminal answered when it failed, else None."""
    old = looked.session or ""
    try:
        here.ports.terminal.tell_pane(placed(looked), f"lem: {slug} replaced")
    except (Unanswered, Refusal) as unanswered:
        return str(unanswered)
    told = Wake(at=now, session=old, why="replaced")
    log.reached(here.folder(slug), told)
    return None


def placed(looked: guard_look.Looked) -> str:
    """The pane the look placed for a line to the task's agent; refused when it placed none,
    which the step's own refusal stops before, as such a session is not alive."""
    if looked.to is None:
        raise Refusal(
            "unplaced",
            f"Lem cannot tell which pane of the session {looked.session} holds the task's agent",
            "the board reads the session again at its next look",
        )
    return looked.to


STEPS = (
    ("status", status),
    ("stopped", guard_stop.stopped),
    ("worked", worked),
    ("restart", restart),
)
