"""`lem session next`: the change of phase, a fresh session for the phase the task's record now
gives, after the leaving agent wrote its record and `handoff.md`. Read the phase left from the
journal. Require a current handoff for that phase and a phase change unless `same`. Refuse
while a step holds the step lock (`hand_checks.at_work`) or a probe of the task stands
(`hand_checks.no_probe`). Open spans go with the task. Refuse if another session took it over.

An update of Lem hands no task over by itself: a live session goes on with its texts, and a
record that this release cannot read is repaired by that live session (`stages/record.md`). But
a session whose plugin folder an update removed has no hooks, and hands its task over with the
why `update` (`cli/plugin_gone.py`): an open that Lem starts by itself after a release, which
waits while a session waits for the plan limit (`limit_hold.AUTOMATIC`). Such a hand-over that
the wait refuses is put on record in Lem's home (`limit_handed.py`), and the board's server
wakes its session with `lem: SLUG update` when the wait ends (`board/duties/handovers.py`). The
fresh session repairs an unreadable record (`opening_unread.py`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.sessions import (
    hand_checks,
    handoff,
    limit_handed,
    log,
    opening,
    opening_unread,
    renames,
)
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

# Why the fresh session opens, on record in its open: a change of phase or the owner's hand
# off, or the hand-over of a session whose plugin folder an update removed.
HANDOFF = "handoff"
UPDATE = limit_handed.UPDATE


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
    here: Here, slug: str, *, same: bool, now: datetime, why: str = HANDOFF
) -> Handed:
    """Open the session of the next phase, or a fresh one of the same phase when `same`, with
    the why `why`; refused while the task's work runs. Under `update`, a record this release
    cannot read opens the session of its repair."""
    newest = newest_of(here, slug)
    try:
        ended = ending(here, slug, newest, same=same)
    except Refusal as refusal:
        if why != UPDATE or refusal.code != unread.CODE:
            raise
        return unread_handed(here, slug, newest, refusal, now)
    checked(here, slug, ended, newest)
    old = here.caller or newest.session
    with limit_handed.noted(here, slug, old, why, now):
        made = opening.open_session(here, slug, why, old, now)
    return handed(here, made, old, ended)


def unread_handed(
    here: Here, slug: str, newest: Open, refusal: Refusal, now: datetime
) -> Handed:
    """The hand-over under `update` of a task whose record this release cannot read: the
    phase of the newest open ends, and the fresh session repairs the record (Lem 0.4.32's
    `unread_handed`)."""
    ended = opening_unread.logged_phase(here.folder(slug))
    checked(here, slug, ended, newest)
    old = here.caller or newest.session
    asked = opening_unread.Asked(slug=slug, why=UPDATE, said=refusal.why, replacing=old)
    with limit_handed.noted(here, slug, old, UPDATE, now):
        made = opening_unread.locked(here, asked, now)
    return handed(here, made, old, ended)


def checked(here: Here, slug: str, ended: str, newest: Open) -> None:
    """Refused while a step of the task runs or a probe of it stands, and for a `handoff.md`
    that is not in its form, not from the phase `ended`, or older than the newest session."""
    hand_checks.at_work(here.where.state, slug)
    hand_checks.no_probe(here.where, slug)
    handoff.checked(here.folder(slug), slug, ended, newest.at)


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
