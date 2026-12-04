"""One Inbox duty for a real workspace and the board URL that reaches it."""

from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import asks, door, reconcile, source, store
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
    if not (source.eligible_rows(rows) or saved.entries or asks.pending(seen)):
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
