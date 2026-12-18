"""`lem proposals tell`: send one message in the repository's review thread. Refuse a stopped Inbox
before writing. A scan has its own thread (`addons/scan/sending.py`).

Retry a pending entry first. Otherwise send the chosen review with its checked page and retro
count, a count alone for an unchanged choice or a withdrawal when no finding is open. Attach and
link the told files and receipt them after the send.

Keep the key on failure unless an attachment was refused (`review_missing.py`). Check a retry
with a closed finding against the thread first (`review_send.found`). Only after the send, take
his picks and close replaced or withdrawn reviews after their last read, so a refused tell saves
no pick.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Literal

import msgspec

from lem.addons.proposals import (
    review_picks,
    review_send,
    review_written,
    told_files,
    told_plan,
)
from lem.app.asks import inbox as inboxes
from lem.records.base import Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    from lem.ports.plannotator import Inbox
    from lem.ports.plannotator_inbox import Sent
    from lem.records.base import Moment

type Went = Literal["review", "count", "withdraw", "nothing"]


class SentOne(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One told file the message carried: the file, its proposals, the thread's link, and
    whether the Inbox gave back a message it took before."""

    path: str = msgspec.field(name="file")
    proposals: tuple[str, ...]
    url: str
    replayed: bool


class Telling(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The message, link, findings and told files, what waits for a verdict and which answers the
    read saved or refused. A retry sends the old entry first, so the retro must run `lem
    proposals review` again.
    """

    went: Went
    again: bool
    entry: int | None
    url: str | None
    asked: tuple[str, ...]
    sent: tuple[SentOne, ...]
    held: tuple[told_plan.Held, ...]
    picks: tuple[review_picks.Took, ...] = ()
    not_taken: tuple[review_picks.NotTaken, ...] = ()


def sent_one(path: str, receipt: Sent) -> SentOne:
    """The told file `path`, in the message the Inbox took as `receipt`."""
    text = Path(path).read_text(encoding="utf-8")
    return SentOne(
        path=path,
        proposals=told_files.names_in(text),
        url=receipt.url,
        replayed=receipt.replayed,
    )


def told(
    inbox: Inbox, checkout: Path, state: Path, now: Moment, explainer: str | None = None
) -> Telling:
    """Send the one message the review thread of `checkout` owes the owner's Inbox now, the
    review with its explainer page `explainer` when one is given, then read the owner's picks
    once; refused before any write when the Inbox does not run."""
    inboxes.running(inbox)
    with reviewer_items.held(state):
        ready = review_written.prepared(state, checkout, now.date(), explainer)
    if ready.entry is None:
        return Telling(
            went="nothing",
            again=False,
            entry=None,
            url=None,
            asked=(),
            sent=(),
            held=ready.held,
        )
    sender = review_send.Sender(inbox=inbox, folder=state)
    if ready.before is None:
        entry, receipt = review_send.sent(sender, ready.entry, now)
    else:
        entry, receipt = review_send.found(sender, ready.entry, ready.before, now)
    taken = review_picks.taken(inbox, state, now.date())
    return Telling(
        went=entry.kind,
        again=ready.again,
        entry=entry.number,
        url=receipt.url,
        asked=entry.asked,
        sent=tuple(sent_one(path, receipt) for path in entry.told),
        held=ready.held,
        picks=taken.picks,
        not_taken=taken.not_taken,
    )
