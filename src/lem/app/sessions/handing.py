"""`lem session next`: the change of phase, a fresh session for the phase the task's record now
gives, after the leaving agent wrote its record and `handoff.md`.

The phase that ends is the record's, never only the one the newest session opened in: of the
state entries the journal holds since that session opened, the newest before the run that gives
the phase the task is in now, else the phase it opened in, so a session that led its task from
the shape through the build hands off from the build (`session.phase_left` on `main`). It
refuses while the record still gives that phase, unless `same` (the owner's "hand off" inside a
phase) or `update` (a session that met the version guard after an update of Lem); and a
`handoff.md` that is not in its form, not from the phase that ends, or older than that session.
Every hand-over waits while a step of the task holds its step lock (`hand_checks.at_work`) or a
probe of the task stands (`hand_checks.no_probe`); a span that is open goes over to the fresh
session. `update` also refuses while the fresh session
would load a plugin of another release than this app. The session that leaves is the caller's,
else the task's newest; it is named `SLUG · handed off`, but the owner's own session of a here
shape keeps its name (`renames.py`), and the line that closes it once the owner has left it is
given for the leaving agent to run in the background. When another session of the task runs
already, which took the task over, it refuses. The open is on record with why it opened:
`handoff`, or `update`.

After an update, a record that this release cannot read (`record-unread`) does not stop the
hand-over: the phase that ends is that of the newest open in the session log, and the fresh
session opens as the one of an unread record (`opening_unread.py`), which repairs it. The guard
refuses the old session the repair, so without this the task would have no session that could.
"""

from typing import TYPE_CHECKING, Literal

import msgspec

from lem.app.sessions import hand_checks, handoff, log, opening, opening_unread, renames
from lem.app.sessions.phase import Phase, phase_noted
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.records.journal.task import StateNoted
from lem.store import tasks, unread

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.acts import Open
    from lem.app.sessions.here import Here
    from lem.records.record import Record

type Why = Literal["handoff", "update"]
UPDATE = "update"


class Handed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The fresh session, the old one, the phase that ended, and the old one's close."""

    task: str
    session: str
    name: str
    phase: Phase
    workspace: str | None
    old: str
    ended: str = msgspec.field(name="from")
    close: str


def hand_on(
    here: Here, slug: str, *, same: bool, now: datetime, why: Why = "handoff"
) -> Handed:
    """Open the session of the next phase, or a fresh one of the same phase when `same` or
    after an update; refused while the task's work runs."""
    newest = newest_of(here, slug)
    try:
        ended = ending(here, slug, newest, same=same or why == UPDATE)
    except Refusal as refusal:
        if why != UPDATE or refusal.code != unread.CODE:
            raise
        return unread_handed(here, slug, newest, refusal, now)
    hand_checks.at_work(here.where.state, slug)
    hand_checks.no_probe(here.where, slug)
    if why == UPDATE:
        hand_checks.loads_this_release(here, slug)
    handoff.checked(here.folder(slug), slug, ended, newest.at)
    old = here.caller or newest.session
    made = opening.open_session(here, slug, why, old, now)
    return handed(here, made, old, ended)


def unread_handed(
    here: Here, slug: str, newest: Open, refusal: Refusal, now: datetime
) -> Handed:
    """The hand-over after an update of a task whose record this release cannot read: the
    phase of the newest open ends, and the fresh session repairs the record."""
    ended = opening_unread.logged_phase(here.folder(slug))
    hand_checks.at_work(here.where.state, slug)
    hand_checks.no_probe(here.where, slug)
    hand_checks.loads_this_release(here, slug)
    handoff.checked(here.folder(slug), slug, ended, newest.at)
    old = here.caller or newest.session
    asked = opening_unread.Asked(slug=slug, why=UPDATE, said=refusal.why, replacing=old)
    return handed(here, opening_unread.locked(here, asked, now), old, ended)


def newest_of(here: Here, slug: str) -> Open:
    """The task's newest session; refused when Lem opened none."""
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is None:
        raise Refusal(
            "no-session",
            f"no session of {slug} is on record, so there is no phase to hand off",
            f"lem session open {slug} opens its first",
        )
    return newest


def handed(here: Here, made: opening.Opened, old: str, ended: str) -> Handed:
    """Name the old session handed off, but the owner's own, and give the change; refused when
    another session of the task took it over."""
    slug = made.task
    close = f"lem session close {slug} --session {old} --why handoff --when-unselected"
    if made.already:
        raise Refusal(
            "taken-over",
            f"another session of {slug} runs already, {made.name} ({made.session})",
            f"this one closes with {close}",
        )
    renames.renamed(here, slug, old, f"{slug} · handed off")
    return Handed(
        task=slug,
        session=made.session,
        name=made.name,
        phase=made.phase,
        workspace=made.workspace,
        old=old,
        ended=ended,
        close=close,
    )


def ending(here: Here, slug: str, newest: Open, *, same: bool) -> str:
    """The phase that ends; refused while the record still gives it."""
    record = tasks.read(here.where.state, slug)
    now = here.phase(record.task)
    if same:
        return now
    ended = left_by(record, newest.at, now) or newest.phase
    if ended == now:
        raise Refusal(
            "same-phase",
            f"the record of {slug} still gives the phase {now}",
            "write the record that ends the phase first, then run this again; for the "
            f"owner's hand off inside a phase, lem session next {slug} --same",
        )
    return ended


def left_by(record: Record, since: datetime, now: str) -> str | None:
    """The phase of the newest state entry since `since` that gives another phase than
    `now`, the one the task is in."""
    noted = [entry for entry in record.journal if isinstance(entry, StateNoted)]
    newer = (entry for entry in reversed(noted) if entry.at >= since)
    phases = (phase_noted(record.task, entry.status, entry.hold) for entry in newer)
    return next((phase for phase in phases if phase not in {None, now}), None)
