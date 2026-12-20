"""The four acts of the guard of a stopped session, each after one more look in the task's lock
(`session.guard_check` on `main`): the status message (`wake --why status`), the restart beside
the stopped session (`open --why stopped`), the stop (`stopped`) and the turn after an unread
status message (`worked`).

Each acts only when the guard still watches the task, its newest session is the one named and
still lives with an idle agent in its pane, and the rule still gives
that step; else it acts on nothing and says why, and the board server's next look asks again.
A restart that names no session is the owner's open of a session from a stopped task's page:
it acts while the stop stands and, when the signs read, no sign of work came after it. A
restart that names one is the server's duty, which never acts over a stop that stands, nor
beside a session whose signs do not read.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.app.sessions.guard_due import due
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.guard_look import Looked
    from lem.app.sessions.guard_rule import Step

WORKING = "working"
# Why a step acted on nothing, each with its words (`session.REFUSALS` on `main`).
REFUSALS = MappingProxyType(
    {
        WORKING: (
            "its session showed a sign of work since the step was due, or a shell command of "
            "it runs, or the step was taken already"
        ),
        "status": "the task is no longer in building, ready or landing with no hold",
        "gone": (
            "the session the step was for is not the task's newest any more, or it no longer "
            "lives in agterm with an agent"
        ),
        "unread": (
            "its session's signs of work do not read, and Lem opens a fresh session beside "
            "such a session only when the owner opens a session from the task's page over its "
            "logged stop"
        ),
    }
)


class Acted(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A step of the guard: the task, the session it was for, whether it acted, why not; for a
    stop whether it stands and whether the session's signs read; for a restart the fresh
    session, whether the old one was told, and what failed; and the line for the owner."""

    task: str
    session: str | None
    acted: bool
    why: str | None = None
    stands: bool | None = None
    read: bool | None = None
    opened: str | None = None
    told: bool | None = None
    problem: str | None = None
    say: str


def refused(slug: str, session: str | None, why: str) -> Acted:
    """The step that acted on nothing, and why."""
    say = f"Lem did nothing for {slug}: {REFUSALS[why]}; the board server's next look asks again"
    return Acted(task=slug, session=session, acted=False, why=why, say=say)


def refusal(looked: Looked, step: Step, named: str | None, now: datetime) -> str | None:
    """Why the step acts on nothing now, a key of REFUSALS, or None when it acts."""
    facts = looked.facts
    if not facts.guarded:
        return "status"
    other = named is not None and not log.same(named, looked.session)
    if not facts.alive or other:
        return "gone"
    if facts.busy:
        return WORKING
    if step == "restart":
        return restart_refusal(looked, named, now)
    found = due(looked.line, facts, now)
    return None if found is not None and found.step == step else WORKING


def active_again(looked: Looked, stop: int) -> bool:
    """A process showed work since the stop, or the transcript proves an answer to
    the wake before it that the guard has yet to put on record."""
    sign = looked.facts.sign
    if sign is None:
        return False
    if looked.facts.read:
        return sign > looked.line.events[stop].at
    wake = looked.line.wake_before(stop)
    return sign >= looked.line.events[wake].at


def restart_refusal(looked: Looked, named: str | None, now: datetime) -> str | None:
    """Why a restart acts on nothing: the owner's own acts over a stop that stands, the
    server's never over one, nor beside signs that do not read."""
    facts = looked.facts
    stop = looked.line.stop_stands()
    if stop is not None and named is None:
        return WORKING if active_again(looked, stop) else None
    if not facts.read:
        return "unread"
    found = due(looked.line, facts, now)
    return None if found is not None and found.step == "restart" else WORKING


def stop_said(slug: str, *, stands: bool, read: bool, again: bool) -> str:
    """The line of a stop: that nothing waits, or why the task waits for the owner."""
    if not stands:
        return (
            f"the stop of {slug} is logged, but work of the task came before it, so the stop "
            "does not stand and nothing waits for the owner"
        )
    why = "its session showed no sign of work after the status message"
    if not read:
        why = (
            "Lem cannot read its session's signs of work, and no work of the task came in "
            "the 10 minutes after the status message"
        )
    elif again:
        why = f"{why} and after its restart"
    return (
        f"the stop of {slug} is logged: {why}, so it waits for the owner, whose lem session "
        f"open {slug} --why stopped opens a fresh session"
    )
