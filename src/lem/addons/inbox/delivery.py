"""Apply one Inbox look, preserving the payload before any call can send it.

The look reads his replies first (`replies.py`), so that no question is replaced or dropped
before a live session heard its reply.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import effects, payload, rules, store, taken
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
    wake of a question this look withdrew, for the question that replaces it."""

    state: Path
    now: Moment
    service: Inbox
    wake: Callable[[str], bool]
    prepare: Callable[[Wait], Entry]
    saved: Record
    problems: list[str] = field(default_factory=list)
    carried: dict[str, Entry] = field(default_factory=dict)

    def run(self, look: Look, live: dict[str, str]) -> Record:
        """Persist the outcome of each effect and continue after a refusal; one problem line
        for each refusal, however many effects it stopped."""
        self.problems.clear()
        self.save(msgspec.structs.replace(self.saved, door=look.door))
        if look.door.running:
            replies(self, live)
        steps = rules.decide(look, self.saved.entries)
        for entry in steps.forget:
            self.update(entry, None)
        effects.applied(self, steps, look)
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
            entry = msgspec.structs.replace(entry, woke=old.woke, woke_to=old.woke_to)
        self.update(entry, entry)
        effects.attempt(self.problem, self.send, entry)

    def send(self, entry: Entry) -> None:
        """On a receipt, keep the link and forget the retried payload."""
        if entry.payload is None:
            return
        sent = self.service.send(entry.payload, entry.wait.session)
        self.update(entry, msgspec.structs.replace(entry, payload=None, sent=sent))

    def withdraw(self, entry: Entry, look: Look) -> None:
        """An already answered question leaves the record without a new message; one that a
        pick by time answered says what Lem took."""
        replaced = rules.can_send(look) and any(
            wait.key == entry.wait.key for wait in look.waits
        )
        said = taken.line(self.state, entry)
        try:
            self.service.send(
                payload.withdrawal(entry, replaced=replaced, taken=said),
                entry.wait.session,
            )
        except Refusal as error:
            if entry.sent is None or not payload.answered(
                entry.sent.message_id, error.why
            ):
                self.problem(error.why)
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
