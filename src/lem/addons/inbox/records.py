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
    """What makes a wait a new message: a changed review, a changed plan summary
    (`summary.identity`) or another stop round, even with no session. Keep `takes` for older
    cards and default the new keys so records of both releases read.
    """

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
    """A sent or pending note, with its stable key, the replies of his that a wake gave to a live
    session (`woke_to`, the newest wake's). Keys beside the old ones (the two-release rule): each
    session a wake reached for those replies (`woke_sessions`); `kept`, a note of the release
    before kept until a session of the task read it; `held`, the wait on which his unsent pick
    keeps the question (`unsent.py`), while its own wait gets his reply's wake (`replies.gone`)."""

    wait: Wait
    key: str
    payload: Payload | None = None
    sent: Sent | None = None
    woke: tuple[str, ...] = ()
    woke_to: str | None = None
    kept: bool = False
    held: Wait | None = None
    woke_sessions: tuple[str, ...] = ()


class Taken(Frozen, frozen=True, kw_only=True):
    """A task's thread and the owner's last message in it whose words the look of Lem 0.4.26 or
    0.4.27 took; this release writes none and keeps each it reads (0.4.29 or later may drop it)."""

    thread: str
    message: str


class Woke(Frozen, frozen=True, kw_only=True):
    """A wake of a task's live session for his pick of Start again (`again_wakes.py`): the
    task, his reply's id, and the session it woke, as `identity.named` names it."""

    task: str
    reply: str
    session: str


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
    # Each wake for a pick of Start again, kept while its task's start again waits for one; a key
    # beside the old ones, which the release before drops (the two-release rule).
    again_woke: tuple[Woke, ...] = ()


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
