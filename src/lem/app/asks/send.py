"""The send of an ask that the task's record holds, and the write of its receipt
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends").

The ask and its idempotency key are on record before the send; the send is its stored text in
its thread with that key, so a second send of the same ask, by this session or a later one,
returns the first message (`plannotator inbox --help`, `idempotency_key`); the receipt is
written after it, with the sender and each question's key in the message.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import stored
from lem.app.decisions.writing import updated
from lem.kernel.errors import Refusal
from lem.model.asks import kept, made
from lem.ports.plannotator_inbox import Message, Sent
from lem.records.asks import Ask, Receipt, Sender
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Inbox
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


def receipt_of(sent: Sent, sender: Sender, now: Moment) -> Receipt:
    """The Inbox's receipt as the ask keeps it, with its sender."""
    return Receipt(
        message_id=sent.message_id,
        thread_id=sent.thread_id,
        url=sent.url,
        at=now,
        sender=sender,
    )


def sent(
    inbox: Inbox, where: tuple[Path, str], ask: Ask, sender: Sender, now: Moment
) -> Ask:
    """Send the ask of the task `where` names (its state folder and its slug) as `sender`, and
    write its receipt; the ask as it is on record after it."""
    state, slug = where
    try:
        receipt = inbox.send(message_of(where, ask))
    except Refusal as refusal:
        raise unsent(ask, slug, refusal) from refusal
    keys = tuple(one.key for one in receipt.questions)
    done = made.received(ask, keys, receipt_of(receipt, sender, now))
    updated(state, slug, partial(kept.kept, ask=done))
    return done
