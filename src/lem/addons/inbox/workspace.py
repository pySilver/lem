"""One Inbox duty for a real workspace and the board URL that reaches it.

The look reads the workspace's records through a parse this process keeps for each state
folder (`survey.Parsed`): each look reads the stamp of every `task.json` again and parses again
only the records whose stamp moved, so it reads them as fresh as a parse of every file would.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import httpx
import msgspec

from lem.addons.inbox import (
    asks,
    door,
    move_step,
    notes,
    picks,
    reconcile,
    source,
    store,
)
from lem.addons.inbox.kept_moves import step as moved_step
from lem.app.owner import looking
from lem.app.sessions import here
from lem.kernel import locks
from lem.store import guard, survey

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.away_read import Away
    from lem.addons.inbox.records import Record
    from lem.records.base import Moment
    from lem.store.places import Workspace


def tick(
    workspace: Workspace,
    now: Moment,
    link: str | None,
    *,
    away: Away,
) -> Record:
    """Move the kept items of release 0.4.34 into the backlog folder (`kept_moves.py`), then
    take the owner's notes on the told files, then his picks on the review's questions, as
    notes and picks of the day of `now` in the machine's local time, before the look and
    whatever waits (`notes.py`, `picks.py`), then look at the workspace, read the Mac as `away`
    does once for the pass; the fault of each step is the problem of the look's record beside
    the look's own, and stops no merge question."""
    today = now.astimezone().date()
    problems = (
        moved_step(workspace),
        notes.step(workspace, today),
        picks.step(workspace, today),
    )
    record = looked(workspace, now, link, away=away)
    for problem in problems:
        record = joined(record, problem)
    return record


def looked(
    workspace: Workspace,
    now: Moment,
    link: str | None,
    transport: httpx.BaseTransport | None = None,
    *,
    away: Away,
) -> Record:
    """Look at a real workspace: first the move of the talks whose owner is away from the Mac
    (`moves.py`), whose problem is the record's beside the look's; then, with an independent
    client and a lock for the Inbox effects, the look. An idle Inbox (nothing waits for the
    owner, no task's ask needs the server, and the record holds nothing) needs no complete look
    and no call of the Inbox's status, a reconciliation does."""
    called = here.bound(workspace.checkout)
    seen = looking.current(called, now, PARSES.records(workspace.state))
    if seen.unknown is not None:
        return store.read(workspace.state)
    moved = move_step.step(called, seen, link, transport, away=away)
    return joined(watched(called, seen, now, link, transport), moved)


def watched(
    called: here.Here,
    seen: looking.Looked,
    now: Moment,
    link: str | None,
    transport: httpx.BaseTransport | None,
) -> Record:
    """The look at the workspace `called` binds, after the move: the record as it is when the
    Inbox is idle, else its reconciliation under the lock of its effects."""
    workspace = called.where
    saved = store.read(workspace.state)
    rows = source.rows_of(seen, now)
    if not (
        any(row.kind not in source.UNSENT for row in rows)
        or saved.entries
        or asks.pending(seen)
    ):
        return saved
    seen.require_complete()
    guard.writable(workspace.state)
    with (
        locks.held(workspace.state / store.LOCK),
        httpx.Client(
            transport=transport, timeout=door.SECONDS, trust_env=False
        ) as http,
    ):
        return reconcile.looked(called, seen, now, link, http)


def joined_line(own: str | None, problem: str | None) -> str | None:
    """The problem `own` of a look, with the `problem` of a step before it beside it."""
    if problem is None:
        return own
    return problem if own is None else f"{own}; {problem}"


def joined(record: Record, problem: str | None) -> Record:
    """The Inbox `record` of a look, with the `problem` of a step before it beside its own."""
    if problem is None:
        return record
    return msgspec.structs.replace(record, problem=joined_line(record.problem, problem))


@dataclass
class Parses:
    """The records of each state folder as the look last parsed them, by the folder; only the
    Inbox's loop reads them."""

    kept: dict[Path, survey.Parsed] = field(default_factory=dict)

    def records(self, state: Path) -> survey.Survey:
        """The records of `state`, each file whose stamp moved parsed again."""
        return self.kept.setdefault(state, survey.Parsed()).records(state)


PARSES = Parses()
