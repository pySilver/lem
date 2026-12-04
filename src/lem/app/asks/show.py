"""`lem ask show SLUG`: what of the task's asks waits for the session, which every session of the
task runs at its start and on a wake (`docs/plans/2026-12-04-questions-on-plannotator.md`, "His
reply when the session that asked is gone" and "A wait from the release before").

It sends each ask that has no receipt as the session that runs it, with the ask's stored
idempotency key, and records that session as its sender (decision 2 of the plan's ladder). It
lists the owner's replies that no `lem ask took` handled, by their ids, and the waits that no ask
carries: an open card question of the release before, and the owner's hold of the interview or
of the criteria with no ask open for it. It reads the Inbox only when an ask needs it, and then
only an Inbox that runs.
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox as inboxes
from lem.app.asks import replies, send
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import kept, made, waits
from lem.records.asks import Kind
from lem.records.base import Frozen
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Inbox
    from lem.records.asks import Ask


class Listed(Frozen, frozen=True, kw_only=True):
    """One ask of the task: its id, its kind, its thread's link once sent, and how many of
    its questions wait."""

    id: str
    kind: Kind
    thread: str | None = None
    waiting: int


class Shown(Frozen, frozen=True, kw_only=True):
    """The task's asks, those this command sent, the owner's replies no `took` handled, and the
    waits no ask carries."""

    asks: tuple[Listed, ...]
    sent: tuple[str, ...]
    replies: tuple[replies.Reply, ...]
    waits: tuple[waits.Wait, ...]


def listed(ask: Ask) -> Listed:
    """The ask as the command lists it."""
    return Listed(
        id=ask.id,
        kind=ask.kind,
        thread=ask.receipt.url if ask.receipt else None,
        waiting=sum(1 for question in ask.questions if question.state == "open"),
    )


def sent_now(
    state: Path, slug: str, inbox: Inbox, claude: str | None
) -> tuple[str, ...]:
    """Send each ask with no receipt as the session that runs the command."""
    unsent = kept.unsent(tasks.read(state, slug))
    sender = made.sender_of(claude)
    done: list[str] = []
    for ask in unsent:
        taken = send.sent(inbox, (state, slug), ask, sender, clock.now())
        done.append(taken.id)
    return tuple(done)


def show(folder: Path, slug: str, inbox: Inbox, claude: str | None) -> Shown:
    """What of the task's asks waits for the session, after the send of each ask with none."""
    state = places.workspace(folder).state
    record = release.checked(state, slug)
    if kept.unsent(record) or kept.read_now(record):
        inboxes.running(inbox)
    sent = sent_now(state, slug, inbox, claude)
    record = tasks.read(state, slug)
    return Shown(
        asks=tuple(map(listed, record.task.asks)),
        sent=sent,
        replies=replies.unhandled(inbox, kept.read_now(record)),
        waits=waits.unasked(record.task),
    )
