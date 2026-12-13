"""`lem proposals tell`: one message a call in the repository's review thread of the owner's Inbox,
the second of the retro's two commands at its step 7 (the plan of 2026-12-13,
`docs/plans/2026-12-13-repository-review-one-message.md`, task 4; the plan of the whole,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decisions 8, 10 and 13).

What goes, in this order (`review_written.prepared`): an entry of `review/sent.json` that waits as
`pending` goes again as it is, and the retro runs `lem proposals review` again after it; with an
explainer page, the review that `lem proposals review` chose, which replaces the current one, the
retro's count inside it; with no page, the count alone when the choice did not change, or the
withdrawal of the current review's questions when no finding is open, the count inside it. A due
review with no page, a page that does not name its findings, and a finding that is no longer open
at the send are refused before anything goes (`review_page.py`). Each message carries the run's
told files, attached and linked, written only for it (`review_carried.py`), and each gets its
receipt after the send (`review_send.py`). A scan's proposals go in the scan's own message.

With no Inbox that runs, it is refused before it writes anything. When the Inbox does not take the
message, the entry stays `pending`, and the next tell sends it again as it is, under the same key.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Literal

import msgspec

from lem.addons.proposals import review_send, review_written, told_files, told_plan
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
    """What a tell sent: the kind of its message, or `nothing`; whether that message waited as
    `pending` and went again as it was, after which the retro runs `lem proposals review`
    again; its number in the review thread and the thread's link; the findings it asks; each
    told file it carried; and each record a verdict still holds back, with why."""

    went: Went
    again: bool
    entry: int | None
    url: str | None
    asked: tuple[str, ...]
    sent: tuple[SentOne, ...]
    held: tuple[told_plan.Held, ...]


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
    review with its explainer page `explainer` when one is given; refused before any write when
    the Inbox does not run."""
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
    entry, receipt = review_send.sent(inbox, state, ready.entry, now)
    return Telling(
        went=entry.kind,
        again=ready.again,
        entry=entry.number,
        url=receipt.url,
        asked=entry.asked,
        sent=tuple(sent_one(path, receipt) for path in entry.told),
        held=ready.held,
    )
