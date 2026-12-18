"""One workspace's record of its Inbox door, questions and notes."""

from enum import StrEnum
from typing import Literal

from lem.addons.inbox.messages import Door, Payload, Sent
from lem.model.owner.looks import Kind
from lem.records.base import Frozen, Moment

# The kind of a stored wait: a row's of today, or the card of a session that the release before
# put in the Inbox, whose entry the next look withdraws. A record of that release still reads,
# with its `takes` (the two-release rule of AGENTS.md).
type Stored = Kind | Literal["card"]


class Wait(Frozen, frozen=True, kw_only=True):
    """The identity of what waits and the facts that make it a new message; `takes` is a card's
    line of the owner's rule of a pick by time, which only a record of the release before holds.
    `summary_digest` names the lead's summary of a plan that waits (`summary.identity`), so that
    another summary is a new message, as another review is for a merge; a key with a default
    beside the old ones, which a record of the release before reads as None (the two-release
    rule of AGENTS.md). `stop_round` identifies a review stop question even when it went
    with no session; an older record reads past the key."""

    key: str
    task: str
    kind: Stored
    since: Moment
    asks: bool = False
    session: str | None = None
    tip: str | None = None
    review_digest: str | None = None
    summary_digest: str | None = None
    takes: str | None = None
    stop_round: int | None = None


class Entry(Frozen, frozen=True, kw_only=True):
    """A sent or pending note, with its stable idempotency key, the replies of his that a wake
    gave to a live session, with that session (`woke_to`), and whether it is a note of the
    release before for the interview's or the criteria's hold, which the look keeps until a
    session of the task read it (`kept`, a key beside the old ones: the two-release rule). `held`
    is the look's wait of the entry's key while the owner's unsent pick keeps its question on a
    wait that still stands (`unsent.py`): the entry keeps its own wait, which his reply wakes
    (`replies.gone`), and the look keeps the entry while its wait equals `held`
    (`rules.action`); a key beside the old ones, which a record of the release before reads as
    None (the two-release rule)."""

    wait: Wait
    key: str
    payload: Payload | None = None
    sent: Sent | None = None
    woke: tuple[str, ...] = ()
    woke_to: str | None = None
    kept: bool = False
    held: Wait | None = None


class Taken(Frozen, frozen=True, kw_only=True):
    """A task's thread and the owner's last message in it whose words the look of Lem 0.4.26 or
    0.4.27 took; this release writes none and keeps each it reads (0.4.29 or later may drop it)."""

    thread: str
    message: str


class Record(Frozen, frozen=True, kw_only=True):
    """The board's last state of the Inbox, with the keys of the effects the last look had no
    time for, which the next look makes first (`unreached`), and, for each task's thread, the
    owner's last message in it whose words the look of Lem 0.4.26 or 0.4.27 took (`taken`), which
    this release reads by no code and writes back as it is, so that 0.4.27 reads them still: the
    two-release rule; 0.4.29 or later may drop it."""

    door: Door = Door()
    entries: tuple[Entry, ...] = ()
    problem: str | None = None
    looked: Moment | None = None
    unreached: tuple[str, ...] = ()
    taken: tuple[Taken, ...] = ()


class Look(Frozen, frozen=True, kw_only=True):
    """The stable facts for one look at a workspace, and its moment: the rows of the
    interview's and the criteria's holds, which make no message (`shaped`, each its key and
    the moment its hold began), the messages of old notes a session of their task read
    (`read`), and the tasks that did not end (`open`; None where the look does not say, which
    keeps every old note)."""

    now: Moment
    door: Door
    waits: tuple[Wait, ...]
    behind: frozenset[str] = frozenset()
    held: frozenset[str] = frozenset()
    shaped: frozenset[tuple[str, Moment]] = frozenset()
    read: frozenset[str] = frozenset()
    open: frozenset[str] | None = None


class Act(StrEnum):
    """The next effect for one saved entry."""

    keep = "keep"
    forget = "forget"
    withdraw = "withdraw"
    retry = "retry"
    recover = "recover"


class Actions(Frozen, frozen=True, kw_only=True):
    """The rules choose effects. Effects keep their own receipts. `recover` holds each pending
    plan message whose wait changed, sent again to find its receipt and then withdrawn
    (`rules.pending`)."""

    forget: tuple[Entry, ...] = ()
    withdraw: tuple[Entry, ...] = ()
    retry: tuple[Entry, ...] = ()
    recover: tuple[Entry, ...] = ()
    send: tuple[Wait, ...] = ()
