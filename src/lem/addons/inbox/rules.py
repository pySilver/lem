"""What to send, keep, forget, retry or withdraw on one look.

What waits for the owner goes to his Inbox whether his mark says away or not, once the Inbox
runs and has a tailnet address. A wait goes one look after it began (its row's `since`), not in
the look that first sees it: at the Mac he often answers in the session within seconds, and a
wait that ended then never reaches the phone. A row whose `since` is older than its wait goes in
the first look that sees it: a merge, whose row carries the task's moment until a merge call
(`model/owner/merges.py`), a task queued after a dropped one, and the note of a task with no
session or a stopped one (`model/owner/need.py`). A `since` after the look's
moment, which only another clock writes, goes at once too.

A question whose session no longer runs the task is kept until a live session runs: its row
stays behind a note (no session of the task runs, or one is still opening), or its wait names no
session that could take a reply. So the look reads its thread and wakes that session before the
question is replaced (`replies.py`).
"""

from datetime import timedelta

from lem.addons.inbox.records import Act, Actions, Entry, Look, Wait

KEPT = frozenset((Act.keep, Act.retry))
type Edits = tuple[tuple[Entry, Act], ...]
# One look of the Inbox (`schedule.INTERVAL`, 10 s on 2026-11-25): a wait younger than it
# waits for the next look.
HOLD = timedelta(seconds=10)
NONE = timedelta(0)


def decide(look: Look, saved: tuple[Entry, ...]) -> Actions:
    """Keep a held answer intact, and send a wait that is one look old."""
    current = {wait.key: wait for wait in look.waits}
    edits = tuple((entry, action(look, entry, current)) for entry in saved)
    return Actions(
        forget=tuple(entry for entry, act in edits if act == Act.forget),
        withdraw=tuple(entry for entry, act in edits if act == Act.withdraw),
        retry=tuple(entry for entry, act in edits if act == Act.retry),
        send=sendable(look, edits),
    )


def sendable(look: Look, edits: Edits) -> tuple[Wait, ...]:
    """The waits with no message or retry yet that are old enough, while the Inbox can take
    them."""
    if not can_send(look):
        return ()
    held = (entry for entry, act in edits if act in KEPT)
    kept = frozenset(entry.wait.key for entry in held)
    new = (wait for wait in look.waits if wait.key not in kept)
    return tuple(wait for wait in new if grown(look, wait))


def grown(look: Look, wait: Wait) -> bool:
    """A wait one look old, or one whose moment is after the look's."""
    age = look.now - wait.since
    return age >= HOLD or age < NONE


def can_send(look: Look) -> bool:
    """The Inbox runs, and the phone can reach it."""
    return look.door.running and bool(look.door.tailnet_url)


def action(look: Look, entry: Entry, current: dict[str, Wait]) -> Act:
    """What one old entry needs, including replacement after a change of session."""
    key = entry.wait.key
    if key in look.held:
        return Act.keep
    wait = current.get(key)
    if entry.sent is None:
        return pending(look, entry, wait)
    if same(look, entry, wait):
        return Act.keep
    if not entry.wait.session:
        return Act.forget
    return Act.withdraw if look.door.running else Act.keep


def same(look: Look, entry: Entry, wait: Wait | None) -> bool:
    """Keep a wait that matches; one whose row stays behind a note; and one whose question
    changed only its session, while the door is closed or no live session can take a reply
    (the new wait names none): so a question of a session that ended stays until a live
    session runs, and the look reads its thread before it replaces it (`replies.py`)."""
    saved = entry.wait
    if saved == wait:
        return True
    if wait is None:
        return saved.key in look.behind
    if can_send(look) and wait.session is not None:
        return False
    return (saved.asks, saved.tip, saved.since, saved.review_digest) == (
        wait.asks,
        wait.tip,
        wait.since,
        wait.review_digest,
    )


def pending(look: Look, entry: Entry, wait: Wait | None) -> Act:
    """A lost reply is retried with its original payload and key."""
    if entry.wait != wait or entry.payload is None:
        return Act.forget
    return Act.retry if can_send(look) else Act.keep
