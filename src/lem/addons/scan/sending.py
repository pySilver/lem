"""The send of `lem scan tell`: at most one message in the scan's home thread. The pending entry
and its told files are saved under the home lock (`home_written.prepared`), and the send runs
outside it (`review_send.py`). Only a message needs the Inbox. A failed send stays pending, with a
new key only for a refused attachment, and a closed finding is checked against the thread before
a retry.

Each newly carried file gets its first receipt in `scan/told/RUN.json`. Then his picks are read
once, which closes the review this message replaced or withdrew (`scan/picks.taken`).
"""

from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, Final, Literal

import msgspec

from lem.addons.proposals import review_picks, review_send
from lem.addons.scan import claims, home_carried, home_written, picks, told
from lem.app.asks import inbox as inboxes
from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen, Moment
from lem.store import reviewer_items

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from lem.addons.proposals.review_sent import Entry, Kind
    from lem.ports.plannotator import Inbox
    from lem.ports.plannotator_inbox import Message, Sent
    from lem.records.scan_runs import Run

type Went = Literal["review", "withdraw", "nothing"]

# What a tell says it sent, by the kind of the entry that went; the scan's review has no count.
WENT: Final[Mapping[Kind, Went]] = MappingProxyType(
    {"review": "review", "withdraw": "withdraw", "count": "nothing"}
)


class SentRun(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A run whose told file the message carried: the run, the file, the thread's link, and
    whether the Inbox gave back a message it took before."""

    run: Moment
    path: str = msgspec.field(name="file")
    url: str
    replayed: bool


class Telling(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The message and link, findings by label, runs told or waiting for verdicts, saved answers
    and whether the claim ended. A pending message sent again calls for another `lem scan
    review`.
    """

    went: Went
    again: bool
    entry: int | None
    url: str | None
    asked: tuple[str, ...]
    sent: tuple[SentRun, ...]
    held: tuple[home_carried.HeldRun, ...]
    picks: tuple[review_picks.Took, ...] = ()
    not_taken: tuple[review_picks.NotTaken, ...] = ()
    ended: bool = True
    # Whether the scan's claim now waits for the owner's reply to its review.
    waits: bool = False


@dataclass(frozen=True, kw_only=True, slots=True)
class Receipts:
    """How the told files of a message of the scan's review get their receipts, in the scan's
    folder `folder` (`review_send.Receipting`)."""

    folder: Path

    def __call__(
        self, entry: Entry, message: Message, receipt: Sent, now: Moment
    ) -> None:
        """Write the receipt of each told file of `entry` that has none yet, naming the
        message `message` that the Inbox took as `receipt`; none for a file that is not
        there."""
        runs = home_carried.by_path(self.folder)
        for named in entry.told:
            path = Path(named)
            run = runs.get(named)
            if run is None or not path.is_file():
                continue
            if not path.with_suffix(".json").is_file():
                told.receipt_written(run, path, message, receipt, now)


def sent_runs(folder: Path, entry: Entry, receipt: Sent) -> tuple[SentRun, ...]:
    """Each run of the scan's folder `folder` whose told file the entry `entry` carried, in the
    message the Inbox took as `receipt`."""
    runs = home_carried.by_path(folder)
    return tuple(
        SentRun(
            run=runs[path].at, path=path, url=receipt.url, replayed=receipt.replayed
        )
        for path in entry.told
        if path in runs
    )


def went_of(
    sender: review_send.Sender, ready: home_written.Prepared, now: Moment
) -> tuple[Entry, Sent]:
    """Send the `pending` entry of `ready` through `sender`, or, for a review that asks a
    finding no longer open, record it sent from the Inbox's own message of it."""
    entry = ready.entry
    if entry is None:
        raise Fault("the scan's review has no entry to send")
    if ready.before is None:
        return review_send.sent(sender, entry, now)
    return review_send.found(sender, entry, ready.before, now)


def running_of(bind: Callable[[], Inbox]) -> Inbox:
    """The owner's Inbox that `bind` gives, refused when it does not run."""
    inbox = bind()
    inboxes.running(inbox)
    return inbox


def told_home(
    home: Path,
    runs: tuple[Run, ...],
    bind: Callable[[], Inbox],
    now: Moment,
    explainer: str | None,
) -> Telling:
    """Send the one message the scan's review of Lem's home folder `home` owes the owner's
    Inbox now, `runs` the scan's runs with no receipt, the review with its page `explainer` when
    one is given, then read the owner's picks once."""
    with reviewer_items.held(home):
        ready = home_written.prepared(home, runs, now.date(), explainer)
    held = home_carried.held_of(claims.folder_of(home), runs)
    if ready.entry is None:
        return Telling(
            went="nothing",
            again=False,
            entry=None,
            url=None,
            asked=(),
            sent=(),
            held=held,
        )
    try:
        inbox = running_of(bind)
    except Refusal as refusal:
        raise review_send.unsent(ready.entry, refusal) from refusal
    return sent_home(home, ready, held, inbox, now)


def sent_home(
    home: Path,
    ready: home_written.Prepared,
    held: tuple[home_carried.HeldRun, ...],
    inbox: Inbox,
    now: Moment,
) -> Telling:
    """Send the entry of `ready` through the owner's Inbox `inbox`, which runs, then read
    the owner's picks once; `held` the runs whose told files wait."""
    folder = claims.folder_of(home)
    sender = review_send.Sender(
        inbox=inbox, folder=home, receipted=Receipts(folder=folder)
    )
    entry, receipt = went_of(sender, ready, now)
    taken = picks.taken(inbox, home, now.date())
    return Telling(
        went=WENT[entry.kind],
        again=ready.again,
        entry=entry.number,
        url=receipt.url,
        asked=entry.shown,
        sent=sent_runs(folder, entry, receipt),
        held=held,
        picks=taken.picks,
        not_taken=taken.not_taken,
    )
