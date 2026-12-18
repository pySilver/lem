"""The send of a pending review entry, outside the lock. The message is made again from the entry
alone, so the same key recovers a lost reply. Only a refused attachment changes the message and
its key (`review_missing.py`).

When the owner decided a finding meanwhile, the tell looks in the thread for the same body and
parent before a retry. A match is recovered with its question keys in order, and a different count
fails. Without a match, the entry is set aside and the tell refused with `review-set-aside`, so no
decided finding goes out.

Under the place's lock, the entry is marked sent and the old review replaced or withdrawn
(`review_sent.went`). Each new told file gets a receipt for its first message, and the receipts of
an earlier or concurrent send stay.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

from lem.addons.proposals import (
    review_missing,
    review_page,
    review_sent,
    told_files,
    told_record,
    told_sends,
)
from lem.addons.proposals.review_place import words_of
from lem.kernel.errors import Fault, Refusal
from lem.ports.plannotator_inbox import Asked, Sent
from lem.records.base import Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    from lem.ports.plannotator_inbox import Message
    from lem.ports.plannotator_messages import Messages
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.base import Moment


class Receipting(Protocol):
    """How the told files of a message that went get their receipts."""

    def __call__(
        self, entry: review_sent.Entry, message: Message, receipt: Sent, now: Moment
    ) -> None:
        """Write the receipt of each told file of `entry` that has none yet, naming the
        message `message` that the Inbox took as `receipt`."""


class Again(Frozen, frozen=True, kw_only=True):
    """A `pending` review that asks a finding no longer open: the newest entry that went
    before it, whose thread the tell reads before it sends that review again, and the findings
    it asks that are no longer open, as its page names them."""

    before: review_sent.Entry
    decided: tuple[str, ...]


def unsent(entry: review_sent.Entry, refusal: Refusal) -> Refusal:
    """The refusal of a send the Inbox did not take: the entry stays `pending`."""
    words = words_of(entry.thread_name)
    return Refusal(
        "told-unsent",
        f"the owner's Inbox did not take the review's message {entry.number}, a {entry.kind} "
        f"({refusal.why})",
        f"it stays pending, and the next {words.command} tell sends it again as it is, under "
        "the same key; run lem doctor for the Inbox",
    )


def send_of(path: str) -> told_sends.Send:
    """The told send of the told file `path`."""
    told = Path(path)
    stem = told_files.stem_of(told)
    if stem is None:
        raise Fault(f"the review carries {path}, which is no told file")
    return stem, told


def receipted(
    entry: review_sent.Entry, message: Message, receipt: Sent, now: Moment
) -> None:
    """Write the receipt of each told file of `entry` that has none yet, naming the message
    `message` that the Inbox took as `receipt`."""
    for path in entry.told:
        send = send_of(path)
        if not told_sends.receipt_of(send).is_file():
            told_record.write(send, message, receipt, now)


@dataclass(frozen=True, kw_only=True, slots=True)
class Sender:
    """Where a review's entry goes and is recorded: the owner's Inbox, the folder of the
    place's `review/sent.json` and of its lock, and how its told files get their receipts."""

    inbox: Messages
    folder: Path
    receipted: Receipting = receipted


def recorded(
    sender: Sender, entry: review_sent.Entry, receipt: Sent, now: Moment
) -> review_sent.Entry:
    """The entry `entry` after the Inbox took it as `receipt`: written `sent`, with the other
    moves of its send, and its told files' receipts; as it is when another tell wrote it
    already."""
    entries = review_sent.read(sender.folder)
    if entries.of(entry.number).state == review_sent.PENDING:
        entries = review_sent.went(entries, entry.number, receipt)
        review_sent.write(sender.folder, entries)
    sender.receipted(entry, review_sent.message_of(entry), receipt, now)
    return entries.of(entry.number)


def sent(
    sender: Sender, entry: review_sent.Entry, now: Moment
) -> tuple[review_sent.Entry, Sent]:
    """Send the `pending` entry `entry`, then record its send; sent again at once without an
    attachment the Inbox refused; refused, with the entry still `pending`, when the Inbox does
    not take it for any other reason."""
    try:
        receipt = sender.inbox.send(review_sent.message_of(entry))
    except Refusal as refusal:
        lighter = lightened(sender.folder, entry, refusal)
        if lighter is None:
            raise unsent(entry, refusal) from refusal
        return sent(sender, lighter, now)
    with reviewer_items.held(sender.folder):
        return recorded(sender, entry, receipt, now), receipt


def lightened(
    folder: Path, entry: review_sent.Entry, refusal: Refusal
) -> review_sent.Entry | None:
    """The `pending` entry `entry` written again without the attachment the Inbox's refusal
    `refusal` names, under a new key, in the place whose folder is `folder`; None for any other
    refusal, or when the entry is no longer `pending` there."""
    lighter = review_missing.without(entry, refusal)
    if lighter is None:
        return None
    with reviewer_items.held(folder):
        entries = review_sent.read(folder)
        if entries.of(entry.number).state != review_sent.PENDING:
            return None
        review_sent.write(folder, entries.put(lighter))
    return lighter


def found(
    sender: Sender,
    entry: review_sent.Entry,
    again: Again,
    now: Moment,
) -> tuple[review_sent.Entry, Sent]:
    """The `pending` review `entry`, which asks a finding no longer open, recorded sent from the
    Inbox's own message of it in the thread of `again.before`, the newest entry that went before
    it; set aside and refused when the thread holds no such message."""
    before = again.before
    thread = sender.inbox.thread(before.thread or "")
    shown = next(
        (
            one
            for one in thread.messages
            if one.body == entry.body and one.reply_to == entry.reply_to
        ),
        None,
    )
    with reviewer_items.held(sender.folder):
        if shown is None:
            raise aside(sender.folder, entry, again.decided)
        receipt = receipt_of(thread, shown, before)
        return recorded(sender, entry, receipt, now), receipt


def receipt_of(thread: Thread, shown: ThreadMessage, before: review_sent.Entry) -> Sent:
    """The receipt of the message `shown` of `thread`, which the Inbox took before its reply
    was lost: its question blocks' keys in their order, and the link of the entry `before`."""
    asked = tuple(
        Asked(key=one.key, prompt=one.prompt or "") for one in shown.questions
    )
    return Sent(
        message_id=shown.id,
        thread_id=thread.thread_id,
        new_thread=False,
        url=before.link or "",
        questions=asked,
        replayed=True,
    )


def aside(folder: Path, entry: review_sent.Entry, decided: tuple[str, ...]) -> Refusal:
    """Write the `pending` review `entry` `set aside` in the place whose folder is `folder`,
    under the lock the caller holds, and give the refusal of the tell: the Inbox never took it,
    and the findings `decided` it asks are no longer open."""
    entries = review_sent.read(folder)
    if entries.of(entry.number).state == review_sent.PENDING:
        review_sent.write(
            folder, review_sent.marked(entries, entry.number, "set aside")
        )
    again = review_page.again_of(words_of(entry.thread_name))
    return Refusal(
        "review-set-aside",
        f"the review's message {entry.number} waited to go again, but it asks "
        f"{review_page.listed(decided)}, no longer open, and the owner's Inbox holds no "
        "message of it; so it is set aside and nothing was sent",
        f"{again}: it chooses again from the findings still open",
    )
