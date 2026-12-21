"""Reconcile what waits with the Inbox's receipts and any live replacement sessions."""

from functools import partial
from typing import TYPE_CHECKING

from lem.addons.inbox import (
    again_wakes,
    asks,
    asks_port,
    client,
    effects,
    old,
    replies,
    store,
)
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.prepare import prepare
from lem.addons.inbox.snapshot import gather

if TYPE_CHECKING:
    import httpx

    from lem.addons.inbox.records import Record
    from lem.app.owner.looking import Looked
    from lem.app.sessions.here import Here
    from lem.records.base import Moment


def looked(
    called: Here,
    seen: Looked,
    now: Moment,
    link: str | None,
    http: httpx.Client,
) -> Record:
    """Translate the board's current waits into the Inbox's rules and effects, within the
    look's time (`door.SECONDS`), then the tasks' asks; name each task's kept old notes in its
    folder."""
    until = effects.deadline()
    view = gather(called, seen, now)
    service = client.Inbox(
        opened=view.look.door, cwd=called.where.checkout, http=http, until=until
    )
    delivery = Delivery(
        state=called.where.state,
        now=now,
        service=service,
        wake=partial(replies.wake, called, now),
        prepare=partial(prepare, called, link, view.facts),
        saved=store.read(called.where.state),
        asks=partial(
            again_wakes.stepped,
            port=asks_port.bound(called, service),
            looks=seen.looks,
            live=view.live,
        ),
        untaken=asks.untaken(seen.looks),
    )
    record = delivery.run(view.look, view.live)
    old.published(called, seen, record)
    return record
