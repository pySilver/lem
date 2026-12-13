"""The second half of `lem proposals tell`: the send of one `pending` entry of the review thread,
then what the send makes true, under the records' lock (the plan of 2026-12-13,
`docs/plans/2026-12-13-repository-review-one-message.md`, task 4).

The message is made again from the entry alone (`review_sent.message_of`), so a send again of an
entry whose reply was lost is the same message under the same key, and the Inbox gives back the
first one. The send runs outside the lock, as the told sends of the release before did. After it
the entry is `sent` with the Inbox's message, thread, link and question keys, the review it
replaces `replaced` or the one it withdraws `withdrawn` (`review_sent.went`), and each told file it
carries for the first time gets its receipt that names this message (`told_record.py`); a told file
an earlier message carried keeps the receipt of that one. When another tell already wrote the
entry `sent` meanwhile, its receipts are written too, and nothing is written again.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import review_sent, told_files, told_record, told_sends
from lem.kernel.errors import Fault, Refusal
from lem.store import reviewer_items

if TYPE_CHECKING:
    from lem.ports.plannotator_inbox import Message, Sent
    from lem.ports.plannotator_messages import Messages
    from lem.records.base import Moment


def unsent(entry: review_sent.Entry, refusal: Refusal) -> Refusal:
    """The refusal of a send the Inbox did not take: the entry stays `pending`."""
    return Refusal(
        "told-unsent",
        f"the owner's Inbox did not take the review's message {entry.number}, a {entry.kind} "
        f"({refusal.why})",
        "it stays pending, and the next lem proposals tell sends it again as it is, under the "
        "same key; run lem doctor for the Inbox",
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


def recorded(
    state: Path, entry: review_sent.Entry, receipt: Sent, now: Moment
) -> review_sent.Entry:
    """The entry `entry` after the Inbox took it as `receipt`: written `sent`, with the other
    moves of its send, and its told files' receipts; as it is when another tell wrote it
    already."""
    entries = review_sent.read(state)
    if entries.of(entry.number).state == review_sent.PENDING:
        entries = review_sent.went(entries, entry.number, receipt)
        review_sent.write(state, entries)
    receipted(entry, review_sent.message_of(entry), receipt, now)
    return entries.of(entry.number)


def sent(
    inbox: Messages, state: Path, entry: review_sent.Entry, now: Moment
) -> tuple[review_sent.Entry, Sent]:
    """Send the `pending` entry `entry`, then record its send; refused, with the entry still
    `pending`, when the Inbox does not take it."""
    try:
        receipt = inbox.send(review_sent.message_of(entry))
    except Refusal as refusal:
        raise unsent(entry, refusal) from refusal
    with reviewer_items.held(state):
        return recorded(state, entry, receipt, now), receipt
