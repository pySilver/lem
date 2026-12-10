"""One Inbox duty for a real workspace and the board URL that reaches it."""

from typing import TYPE_CHECKING

import httpx
import msgspec

from lem.addons.inbox import asks, before, door, reconcile, source, store, week
from lem.app.owner import looking
from lem.app.sessions import here
from lem.kernel import locks
from lem.model.owner import waiting
from lem.store import guard

if TYPE_CHECKING:
    from lem.addons.inbox.records import Record
    from lem.records.base import Moment
    from lem.store.places import Workspace


def tick(
    workspace: Workspace,
    now: Moment,
    link: str | None,
    transport: httpx.BaseTransport | None = None,
    *,
    local: week.Local,
) -> Record:
    """Send the weekly digest when it is due and take the owner's notes on the told files,
    before the look and whatever waits (`before.py`), then look at the workspace; the fault of
    each step is the problem of the look's record beside the look's own, and stops no merge
    question. His words in the tasks' threads were taken before, for every workspace at once
    (`schedule.py`, `words.py`)."""
    problems = before.steps(workspace, local, transport)
    record = looked(workspace, now, link, transport)
    for problem in problems:
        record = joined(record, problem)
    return record


def looked(
    workspace: Workspace,
    now: Moment,
    link: str | None,
    transport: httpx.BaseTransport | None = None,
) -> Record:
    """Look at a real workspace, with an independent client and a lock for the Inbox effects;
    an idle Inbox (nothing waits for the owner, no task's ask needs the server, and the record
    holds nothing) needs no complete look and no call of the Inbox's status, a reconciliation
    does."""
    called = here.bound(workspace.checkout)
    seen = looking.current(called, now)
    saved = store.read(workspace.state)
    if seen.unknown is not None:
        return saved
    rows = waiting.rows(seen.looks, now=now)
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
