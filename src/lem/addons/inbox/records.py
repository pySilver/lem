"""One workspace's record of its Inbox door, questions and notes."""

from enum import StrEnum

from lem.addons.inbox.messages import Door, Payload, Sent
from lem.model.owner.looks import Kind
from lem.records.base import Frozen, Moment


class Wait(Frozen, frozen=True, kw_only=True):
    """The identity of what waits and the facts that make it a new message: a card's line of
    the owner's rule of a pick by time too (`takes`, a key that Lem 0.4.7 reads past), so that
    a change of his settings sends the question again with the line that is true now."""

    key: str
    task: str
    kind: Kind
    since: Moment
    asks: bool = False
    session: str | None = None
    tip: str | None = None
    review_digest: str | None = None
    takes: str | None = None


class Entry(Frozen, frozen=True, kw_only=True):
    """A sent or pending note, with its stable idempotency key, and the replies of his that
    a wake gave to a live session, with that session (`woke_to`, a key that Lem 0.4.6 reads
    past)."""

    wait: Wait
    key: str
    payload: Payload | None = None
    sent: Sent | None = None
    woke: tuple[str, ...] = ()
    woke_to: str | None = None


class Record(Frozen, frozen=True, kw_only=True):
    """The board's last state of the Inbox, with the keys of the effects the last look had no
    time for, which the next look makes first (`unreached`, a key that Lem 0.4.6 reads past)."""

    door: Door = Door()
    entries: tuple[Entry, ...] = ()
    problem: str | None = None
    looked: Moment | None = None
    unreached: tuple[str, ...] = ()


class Look(Frozen, frozen=True, kw_only=True):
    """The stable facts for one look at a workspace, and its moment."""

    now: Moment
    door: Door
    waits: tuple[Wait, ...]
    behind: frozenset[str] = frozenset()
    held: frozenset[str] = frozenset()


class Act(StrEnum):
    """The next effect for one saved entry."""

    keep = "keep"
    forget = "forget"
    withdraw = "withdraw"
    retry = "retry"


class Actions(Frozen, frozen=True, kw_only=True):
    """The rules choose effects. Effects keep their own receipts."""

    forget: tuple[Entry, ...] = ()
    withdraw: tuple[Entry, ...] = ()
    retry: tuple[Entry, ...] = ()
    send: tuple[Wait, ...] = ()
