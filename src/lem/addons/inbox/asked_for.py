"""The one sent question the owner's reply can answer, found in the board's record of the Inbox
(`records.Record`). The command gives it to the app, which imports no add-on. With no thread, or
with two matches, the reply proves nothing.

A merge, and his Repair on it, match by task and tip. A withdrawal removes an older read, so the
review digest need not match; the digest of the merge question goes with his Repair, which
sends only the fix of the read it showed (`merge_asked`). After a Repair with no note, the
question of what to repair has its own key (`merges.repair_key`) at that tip. A review stop
matches by its `blocked` row and round, and a breaker by its task.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.addons.inbox import store
from lem.model.owner import merges
from lem.ports.plannotator_messages import Put

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.addons.inbox.records import Entry, Wait

# Lem's merge question and the identity of the read it showed (`merge_asked`).
type Asked = tuple[Put | None, str | None]


def merge_put(state: Path, slug: str, tip: str) -> Put | None:
    """Lem's merge question of the task `slug` at the tip `tip`."""
    return put_of(state, slug, partial(merge_at, tip))


def merge_asked(state: Path, slug: str, tip: str) -> Asked:
    """Lem's merge question of the task `slug` at the tip `tip`, and the identity of the merge
    agent's read it showed (`merges.identity`), from one entry of one read of the record, so
    that a replacement of the question between two reads never pairs one question with the
    read of another; (None, None) with no such one question."""
    entries = store.read(state).entries
    found = [
        entry
        for entry in entries
        if entry.wait.task == slug and merge_at(tip, entry.wait) and put_from(entry)
    ]
    if len(found) != 1:
        return None, None
    return put_from(found[0]), found[0].wait.review_digest


def merge_at(tip: str, wait: Wait) -> bool:
    """Whether `wait` is a merge's at the tip `tip`, and not the question of what to repair."""
    return at_tip(tip, wait) and wait.key != merges.repair_key(wait.task)


def repair_put(state: Path, slug: str, tip: str) -> Put | None:
    """Lem's question of what to repair, after the owner's Repair with no note on the merge
    question of the task `slug` at the tip `tip`."""
    return put_of(state, slug, partial(repair_at, tip))


def repair_at(tip: str, wait: Wait) -> bool:
    """Whether `wait` is the question of what to repair at the tip `tip`."""
    return at_tip(tip, wait) and wait.key == merges.repair_key(wait.task)


def at_tip(tip: str, wait: Wait) -> bool:
    """Whether `wait` is of the kind `merge` at the tip `tip`."""
    return wait.kind == "merge" and wait.tip == tip


def stop_put(state: Path, slug: str, stop_round: int) -> Put | None:
    """Lem's question of the review's stop of the task `slug` at round `stop_round`."""
    return put_of(
        state,
        slug,
        lambda wait: wait.kind == "blocked" and wait.stop_round == stop_round,
    )


def breaker_put(state: Path, slug: str) -> Put | None:
    """Lem's question of the breaker that stopped the task `slug`."""
    return put_of(state, slug, lambda wait: wait.kind == "breaker")


def put_of(state: Path, slug: str, fits: Callable[[Wait], bool]) -> Put | None:
    """The one sent question of the task `slug` whose wait `fits`; None for none or more."""
    entries = store.read(state).entries
    asked = [entry for entry in entries if entry.wait.task == slug]
    puts = [put_from(entry) for entry in asked if fits(entry.wait)]
    found = [put for put in puts if put is not None]
    return found[0] if len(found) == 1 else None


def put_from(entry: Entry) -> Put | None:
    """The question the Inbox took for the entry; None before the Inbox took its message with a
    thread."""
    sent = entry.sent
    if sent is None or not sent.thread_id:
        return None
    return Put(thread_id=sent.thread_id, message_id=sent.message_id)
