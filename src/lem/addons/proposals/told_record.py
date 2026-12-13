"""The receipt of one told send, `told/KIND-DAY-N.json` beside its file (`told_files.py`),
written after the Inbox took the message that carried the file: that message, its thread and the
proposals' numbers, which the look at the owner's notes reads. One message may carry several told
files, each of which gets its own receipt that names it (the plan of 2026-12-13,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decision 5); a told file that a later
message carries again keeps the receipt of the message that first carried it, so `write` runs once
for a file, for the message that sent it first (`told_plan.py`: plan, write, send, receipt).

The release before reads `told/` too (its `told_plan.planned` the told files,
`notes_open.receipts_of` the receipts), so this form changes only by the two-release rule; a key
a later release adds is read past (`lem.records.base`).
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
