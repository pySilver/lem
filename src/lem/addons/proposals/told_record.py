"""The receipt of one told send, `told/KIND-DAY-N.json` beside its file (`told_files.py`),
written after the Inbox took the message: the message, its thread and the proposals' numbers,
which the look at the owner's notes reads.

A new file in a new folder: no reader of the release before opens `told/` (the two-release
rule), and a key a later release adds is read past (`lem.records.base`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import told_files
from lem.addons.proposals.record import Kind
from lem.kernel import files
from lem.records.base import Day, Frozen, Moment

if TYPE_CHECKING:
    from lem.addons.proposals.told_sends import Send
    from lem.ports.plannotator_inbox import Message, Sent


class ToldRecord(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The receipt of one told send: the record's kind and day, the send's number, its file, the
    proposals' numbers, the thread's name and the key, and the Inbox's message, thread and
    link, and when it went."""

    kind: Kind
    date: Day
    send: int
    path: str = msgspec.field(name="file")
    proposals: tuple[int, ...]
    thread: str
    idempotency_key: str
    message_id: str
    thread_id: str
    url: str
    at: Moment


def write(send: Send, message: Message, sent: Sent, now: Moment) -> None:
    """Write the receipt of the told send `send`, whose message `message` the Inbox took as
    `sent`, beside its file."""
    stem, path = send
    record = ToldRecord(
        kind=stem.kind,
        date=stem.day,
        send=stem.send,
        path=path.name,
        proposals=told_files.numbers_in(path.read_text(encoding="utf-8")),
        thread=message.thread,
        idempotency_key=message.idempotency_key or "",
        message_id=sent.message_id,
        thread_id=sent.thread_id,
        url=sent.url,
        at=now,
    )
    formatted = msgspec.json.format(msgspec.json.encode(record), indent=2)
    files.write_whole(path.with_suffix(".json"), b"".join((formatted, b"\n")))
