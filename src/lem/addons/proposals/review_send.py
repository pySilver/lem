"""The second half of `lem proposals tell` and of `lem scan tell`: the send of one `pending` entry
of a review thread, then what the send makes true, under the lock of the folder that holds its
`review/sent.json` (the plan of 2026-12-13,
`docs/plans/2026-12-13-repository-review-one-message.md`, task 4;
`docs/plans/2026-12-14-scan-review-in-lem-home.md`, decisions 1 and 9). The caller gives the place
and how the told files of its message get their receipts (`Sender`): a repository's
`told/KIND-DAY-N.json` (`receipted`), or the scan's `scan/told/RUN.json`.

The message is made again from the entry alone (`review_sent.message_of`), so a send again of an
entry whose reply was lost is the same message under the same key, and the Inbox gives back the
first one. The send runs outside the lock, as the told sends of the release before did. After it
the entry is `sent` with the Inbox's message, thread, link and question keys, the review it
replaces `replaced` or the one it withdraws `withdrawn` (`review_sent.went`), and each told file it
carries for the first time gets its receipt that names this message (`told_record.py`); a told file
an earlier message carried keeps the receipt of that one. When another tell already wrote the
entry `sent` meanwhile, its receipts are written too, and nothing is written again.

A `pending` entry that the Inbox refuses for one attachment goes again at once without that file,
under a new key that the entry keeps (`review_missing.py`); any other refusal leaves it `pending`
as it was, and the next tell sends it again under the same key.

A `pending` review that asks a finding the owner decided since it was written is not sent again
blind (`found`; the plan of the picks, `docs/plans/2026-12-13-review-picks-keep-or-drop.md`,
decision 6): the tell reads the review thread once, outside the lock, and looks for a message
whose body and the message it answers are the entry's. Found, the Inbox took the review and only
its reply was lost: the entry is recorded sent from that message (its id, the thread, the link of
the entry that went before, its question blocks' keys in their order, `replayed`), and nothing is
sent; `Entry.keyed` faults on a count of keys that differs. Not found, the Inbox never took it:
the entry is `set aside` and the tell is refused with `review-set-aside`, so nothing asks the
decided finding, and the agent runs the review command of its place again.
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
