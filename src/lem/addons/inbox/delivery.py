"""Apply one Inbox look, preserving the payload before any call can send it.

The look reads his replies first (`replies.py`), so that no question is replaced or dropped
before a live session heard its reply. It marks each note of the release before for the
interview's or the criteria's hold as kept (`old.marked`) before its rules run, so that no rule
withdraws it before a session read it. After the rows' effects, it does what the tasks' asks need
of the server (`asks.py`); with an Inbox that does not run, it names each task whose pick it
cannot take (`untaken`) as a problem of the look.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import (
    effects,
    old,
    page_look,
    payload,
    refused,
    rules,
    store,
    unsent,
)
from lem.addons.inbox.replies import replies
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.addons.inbox.client import Inbox
    from lem.addons.inbox.records import Entry, Look, Record, Wait
    from lem.records.base import Moment


@dataclass(slots=True, kw_only=True)
class Delivery:
    """One workspace's held record and its session and Inbox effects; `carried` keeps the
    wake of a question this look withdrew, for the question that replaces it; `untaken` are
    the problem lines of the picks the server cannot take while the Inbox does not run."""

    state: Path
    now: Moment
    service: Inbox
    wake: Callable[[str], bool]
    prepare: Callable[[Wait], Entry]
    saved: Record
    asks: Callable[[Delivery], None] | None = None
    untaken: tuple[str, ...] = ()
    problems: list[str] = field(default_factory=list)
    carried: dict[str, Entry] = field(default_factory=dict)

    def run(self, look: Look, live: dict[str, str]) -> Record:
        """Persist the outcome of each effect and continue after a refusal; one problem line
        for each refusal, however many effects it stopped."""
        self.problems.clear()
        self.save(msgspec.structs.replace(self.saved, door=look.door))
        self.save(old.marked(self.saved, look))
        if look.door.running:
            replies(self, live)
        steps = rules.decide(look, self.saved.entries)
        for entry in steps.forget:
            self.update(entry, None)
        effects.applied(self, steps, look)
        asked(self, look)
        problem = "; ".join(dict.fromkeys(self.problems)) or None
        self.save(msgspec.structs.replace(self.saved, problem=problem))
        return self.saved

    def new(self, wait: Wait) -> None:
        """A failed withdrawal keeps its row and prevents a replacement send."""
        if any(entry.wait.key == wait.key for entry in self.saved.entries):
            return
        try:
            entry = self.prepare(wait)
        except Refusal as error:
            self.problem(error.why)
            return
        old = self.carried.get(wait.key)
        if old is not None:
            entry = msgspec.structs.replace(
                entry,
                woke=old.woke,
                woke_to=old.woke_to,
                woke_sessions=old.woke_sessions,
            )
        self.update(entry, entry)
        effects.attempt(self.problem, self.send, entry)

    def send(self, entry: Entry) -> None:
        """Keep the receipt's link and the owner's look at a merge page even on a retry: the Inbox
        returns the first message for the key. A refused attachment needs a new payload and key
        (`refused.without`). On any other failure retry with both as they were.
        """
        if entry.payload is None:
            return
        try:
            sent = self.service.send(entry.payload, entry.wait.session)
        except Refusal as error:
            lighter = refused.without(entry, error.why)
            if lighter is None:
                raise
            self.update(entry, lighter)
            self.send(lighter)
            return
        self.update(entry, msgspec.structs.replace(entry, payload=None, sent=sent))
        page_look.looked(self.state, entry, self.now)

    def withdraw(self, entry: Entry, look: Look) -> None:
        """An already answered question leaves the record without a new message. A
        withdrawal that the owner's unsent pick refused goes again as a replace on purpose, or
        leaves the question with his pick while its wait still stands (`unsent.py`)."""
        replaced = rules.can_send(look) and any(
            wait.key == entry.wait.key for wait in look.waits
        )
        sent = payload.withdrawal(entry, replaced=replaced)
        try:
            self.service.send(sent, entry.wait.session)
        except Refusal as error:
            answered = entry.sent is not None and payload.answered(
                entry.sent.message_id, error.why
            )
            if not answered and not unsent.ended(self, entry, look, sent, error.why):
                return
        self.carried[entry.wait.key] = entry
        self.update(entry, None)

    def problem(self, why: str) -> None:
        """The latest failure reaches the board and leaves the payload for retry."""
        self.problems.append(why)

    def update(self, old: Entry, new: Entry | None) -> None:
        """Replace the entry for one row and publish the record."""
        kept = tuple(
            entry for entry in self.saved.entries if entry.wait.key != old.wait.key
        )
        entries = kept if new is None else (*kept, new)
        after = msgspec.structs.replace(self.saved, entries=entries)
        self.save(after)

    def save(self, after: Record) -> None:
        """Keep the last form on disk, including its look time."""
        state, now = self.state, self.now
        self.saved = store.write(state, self.saved, after, now)


def asked(delivery: Delivery, look: Look) -> None:
    """What the tasks' asks need of the server; with an Inbox that does not run, each pick it
    cannot take is a problem of the look."""
    if not look.door.running:
        delivery.problems.extend(delivery.untaken)
    elif delivery.asks is not None:
        delivery.asks(delivery)
