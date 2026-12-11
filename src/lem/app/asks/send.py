"""The send of an ask that the task's record holds, and the write of its receipt
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends").

The ask and its idempotency key are on record before the send; the send is its stored text in
its thread with that key, so a second send of the same ask, by this session, a later one or Lem's
server, returns the first message (`plannotator inbox --help`, `idempotency_key`; the same holds
when the two senders differ: a run of 0.29.18 on 2026-12-04, by the case of
`tests/contract/test_plannotator.py` read at 2b0b24b0c, which no test runs now); the receipt is
written after it, with the sender and each question's key in the message, onto the ask as the
record holds it then. A receipt of a send the Inbox returned from before (`replayed`) leaves one
already on record as it is: that one names the sender of the message. The receipt keeps when the
ask reached the owner's Inbox, where the weekly digest's count of his waits starts each wait
(`addons/inbox/waited.py`).

A line or the criteria of a talk wait in the task's session alone (`model/asks/place.py`), and
no path sends them: their send is refused before anything reaches the Inbox. A talk's page
(`Ask.at_mac`) is an ask of the Inbox, sent here as any other.

Before the send, the stored text is read as the Inbox reads it (`model/asks/inbox_blocks.py`):
an ask whose question block the Inbox would open or end on another line than Lem is not sent,
and stays on record with no receipt. Each send passes here: `lem ask put`, whose check refused
such a text before it was recorded; the send again of `lem ask show` and of the board's server
of an ask on record with no receipt; and the criteria's ask, whose drafted text was checked before
it was recorded (`criteria_draft.py`). When the Inbox gives another number of question keys
than the ask holds (a block whose lines agree but whose body the Inbox does not read as a
question), the receipt is kept with no key bound and the send is refused: his answers there
would bind to the wrong questions.

A withdrawal decided while the send was under way (a `lem ask close`) is kept with its words, and
the receipt's write puts it due with the keys the receipt gives (`model/asks/held.py`); this
command runs it at once, so the question leaves his Inbox within it, whether a session runs or
not.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import due, stored
from lem.app.decisions.writing import updated
from lem.kernel.errors import Refusal
from lem.model.asks import inbox_blocks, kept, place, reading
from lem.ports.plannotator_inbox import Message, Sent
from lem.records.asks import Ask, Receipt, Sender
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_messages import Messages
    from lem.records.base import Moment


def message_of(where: tuple[Path, str], ask: Ask) -> Message:
    """The Inbox message of the ask of the task `where` names: its stored text in the task's
    thread, with its key and the files it attaches, each by its path in the task's folder."""
    state, slug = where
    folder = places.task_folder(state, slug)
    return Message(
        thread=ask.thread,
        body=stored.text_of(state, slug, ask),
        subject=ask.title or None,
        attachments=tuple(str(folder / path) for path in ask.attachments),
        idempotency_key=ask.idempotency_key,
    )


def unsent(ask: Ask, slug: str, refusal: Refusal) -> Refusal:
    """The refusal of a send the Inbox did not take, with the ask on record to send again."""
    return Refusal(
        refusal.code,
        f"{refusal.why}; the ask {ask.id} of {slug} is on record and waits for its send",
        f"{refusal.fix}; lem ask show {slug} sends it as the session that runs it",
    )


def checked(message: Message, ask: Ask, slug: str) -> None:
    """Refuse the send of `message`, the ask `ask` of the task `slug`, when the Inbox would read
    a question block of it from another first line or to another last line than Lem does."""
    parsed = reading.read(message.body, ask.path)
    fault = inbox_blocks.fault(parsed.inbox, parsed.blocks)
    if fault is None:
        return
    raise Refusal(
        "ask-blocks",
        f"the ask {ask.id} of {slug} lacks {fault}; it is on record with no receipt, and Lem "
        "does not send it",
        f'run lem ask close {slug} {ask.id} --why "asked again", then put the ask again with '
        "each `:::` line kept out of its question blocks",
    )


def delivered(inbox: Messages, message: Message, ask: Ask, slug: str) -> Sent:
    """The Inbox's receipt of `message`, the ask `ask` of the task `slug`, after the check of
    its blocks; a send the Inbox did not take is refused with the ask on record."""
    checked(message, ask, slug)
    try:
        return inbox.send(message)
    except Refusal as refusal:
        raise unsent(ask, slug, refusal) from refusal


def keys_differ(ask: Ask, slug: str, keys: int) -> Refusal:
    """The refusal of a message whose question keys the Inbox counted otherwise than the ask."""
    return Refusal(
        "ask-keys",
        f"the owner's Inbox read {keys} questions in the message of the ask {ask.id} of {slug}, "
        f"which holds {len(ask.questions)}, so Lem cannot bind his answers there to its "
        "questions",
        f'run lem ask close {slug} {ask.id} --why "asked again", which withdraws the whole '
        "message, then put the ask again with the question of each block on a line of its "
        "own that is no option and no `Recommended:` line, and starts with no arrow (`→`, "
        "`->` or `=>`), which the Inbox reads as the recommendation",
    )


def receipt_of(
    inbox: Messages, sent: Sent, sender: Sender, ask: Ask, now: Moment
) -> Receipt:
    """The Inbox's receipt of `ask` as the ask keeps it, with its sender and the moment the ask
    reached the owner's Inbox: `now`, Lem's clock before a first send; for a send the Inbox
    returned from before (`replayed`) to an ask with no receipt on record, the `created_at` of
    that message in its thread, one read on that path only, never the clock of the send again
    (decision 10 of the task), and the moment the ask was written when the thread no longer
    holds the message."""
    reached = now
    if sent.replayed and ask.receipt is None:
        thread = inbox.thread(sent.thread_id)
        found = (one.created_at for one in thread.messages if one.id == sent.message_id)
        reached = next(found, ask.asked)
    return Receipt(
        message_id=sent.message_id,
        thread_id=sent.thread_id,
        url=sent.url,
        at=reached,
        sender=sender,
    )


def sent(
    inbox: Messages, where: tuple[Path, str], ask: Ask, sender: Sender, now: Moment
) -> Ask:
    """Send the ask of the task `where` names (its state folder and its slug) as `sender`, and
    write its receipt; then run at once each withdrawal the ask owes, as one decided while the
    send was under way (`model/asks/held.py`), whose failure stays due; the ask as it is on
    record after it. Refused before the send, with the ask on record and no receipt, when the
    Inbox would read a question block of its stored text on other lines than Lem."""
    state, slug = where
    place.sendable(ask, slug)
    receipt = delivered(inbox, message_of(where, ask), ask, slug)
    change = partial(
        kept.received,
        ask_id=ask.id,
        keys=tuple(one.key for one in receipt.questions),
        receipt=receipt_of(inbox, receipt, sender, ask, now),
        replayed=receipt.replayed,
    )
    updated(state, slug, change)
    due.withdrew(state, slug, inbox, ask.id)
    saved = tasks.read(state, slug)
    if len(receipt.questions) != len(ask.questions):
        raise keys_differ(ask, slug, len(receipt.questions))
    return next(one for one in saved.task.asks if one.id == ask.id)
