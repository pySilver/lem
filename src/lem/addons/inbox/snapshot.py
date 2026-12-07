"""Translate the board's waits into one Inbox reconciliation."""

from typing import TYPE_CHECKING

from lem.addons.inbox import door, explaining, held, old, source
from lem.addons.inbox.live import live_of
from lem.addons.inbox.records import Look
from lem.model.owner import waiting
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.owner.looking import Looked
    from lem.app.sessions.here import Here
    from lem.records.base import Moment


class Snapshot(Frozen, frozen=True, kw_only=True):
    """One look, its board rows and the live sessions for replies."""

    look: Look
    facts: tuple[source.RowFacts, ...]
    live: dict[str, str]


def gather(called: Here, seen: Looked, now: Moment) -> Snapshot:
    """Read the session ids once and use them for every part of the reconciliation, with the
    old notes each task's sessions read (`old.read_of`) and the merge rows held while their
    explainer page is owed (`explaining.held`)."""
    sessions = live_of(called, seen)
    facts = source.facts(seen, sessions, now, called.folder)
    skill = explaining.skill_of(called)
    paged = explaining.held(called.folder, facts, skill)
    look = look_of(facts, seen, now, old.read_of(called, seen), paged=paged)
    return Snapshot(look=look, facts=facts, live=sessions)


def look_of(
    facts: tuple[source.RowFacts, ...],
    seen: Looked,
    now: Moment,
    read: frozenset[str],
    *,
    paged: frozenset[str],
) -> Look:
    """Keep rows hidden by a stopped or currently active session in the record; name the rows
    of the interview's and the criteria's holds, which make no message, and the old notes a
    session read (`read`); make no wait for a merge row held while its explainer page is owed
    (`paged`), which stays behind as a row behind a note does."""
    candidates = map(source.wait_of, facts)
    waits = tuple(
        wait for wait in candidates if wait is not None and wait.key not in paged
    )
    present = waiting.rows(seen.looks, now=now)
    return Look(
        now=now,
        door=door.status(),
        waits=waits,
        behind=frozenset(row.key for row in present) - {wait.key for wait in waits},
        held=held.keys(seen),
        shaped=source.shaped_rows(present, seen),
        read=read,
        open=old.open_tasks(seen),
    )
