"""`lem session open` for a task whose record this Lem cannot read (`record-unread`): the task's
own session, which repairs the record (the owner's ruling of 2026-12-08, "The task runs on").

Nothing of the task is read beyond its slug: the session opens in the phase of its newest open in
the session log, `build` when the log names none, in the workspace of that open
(`placing.opening_named`), on a brief that names the stage of the repair and the refusal's words
(`brief.unread_facts`). The open goes to the session log with no read of the record, which
`log.reached` would refuse, so the act says the task has not ended. A task whose record reads
opens as every other does (`opening.py`), and the session that still carries the task is given
as there. A live session of the task repairs the record itself (`stages/record.md`), so a
session opens here for a task that has none, by `lem session open SLUG --why record` as the
refusal says, and for the session whose plugin folder an update removed, by its hand-over
under `update` (`handing.unread_handed`), which names the session it replaces, so that the old
one is not given as the one that carries the task. Its launch waits, as `opening.py`'s does,
while a task's session waits for the plan limit and Lem starts the open by itself
(`limit_hold.checked`).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import brief, limit_hold, log, opening, placing
from lem.app.sessions.acts import Open
from lem.app.sessions.phase import BUILD, Phase
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.store import tasks, unread

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here

PHASES: tuple[Phase, ...] = ("shape", "build", "land", "fast")


class Asked(Frozen, frozen=True, kw_only=True):
    """The open of an unread record's session: the task, why it opens, the refusal's words,
    and the session it replaces, which a hand-over names (`handing.unread_handed`)."""

    slug: str
    why: str
    said: str
    replacing: str | None = None


def opened(here: Here, slug: str, why: str, now: datetime) -> opening.Opened:
    """Open the task's session, or give the one that carries it; a task whose record does not
    read gets its session to repair it."""
    try:
        tasks.read(here.where.state, slug)
    except Refusal as refusal:
        if refusal.code != unread.CODE:
            raise
        return locked(here, Asked(slug=slug, why=why, said=refusal.why), now)
    return opening.open_session(here, slug, why, None, now)


def locked(here: Here, asked: Asked, now: datetime) -> opening.Opened:
    """`unread_held` under the task's lock."""
    with locks.held(here.folder(asked.slug) / opening.LOCK):
        return unread_held(here, asked, now)


def logged_phase(folder: Path) -> Phase:
    """The phase of the task's newest open in its session log, `build` for none."""
    newest = log.newest_open(log.read(folder))
    named = newest.phase if newest else None
    return next((phase for phase in PHASES if phase == named), BUILD)


def unread_held(here: Here, asked: Asked, now: datetime) -> opening.Opened:
    """The session that still carries the task, else a new one, under the task's lock."""
    phase = logged_phase(here.folder(asked.slug))
    running = opening.already(here, asked.slug, phase, asked.replacing, now)
    if running is not None:
        return running
    limit_hold.checked(here, asked.why, now)
    return launched(here, asked, phase, now)


def briefed(here: Here, asked: Asked, phase: Phase) -> str:
    """Write the brief of the repair, and give the launch line of the session's seat."""
    facts = brief.unread_facts(here, asked.slug, phase, asked.why, asked.said)
    return opening.launch_line(here, brief.write(here.folder(asked.slug), facts))


def launched(here: Here, asked: Asked, phase: Phase, now: datetime) -> opening.Opened:
    """Open the session on its launch line, and put the open on record with no read of the
    task's record."""
    slug = asked.slug
    made = placing.opening_named(here, slug, (), briefed(here, asked, phase))
    session = here.ports.terminal.open(made)
    act = Open(
        at=now,
        session=session,
        name=slug,
        phase=phase,
        why=asked.why,
        workspace=made.workspace,
    )
    log.append(here.folder(slug), act)
    return opening.Opened(
        task=slug,
        session=session,
        name=slug,
        phase=phase,
        already=False,
        workspace=made.workspace,
    )
