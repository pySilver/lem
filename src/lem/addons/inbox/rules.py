"""What to send, keep, forget, retry, recover or withdraw on one look.

A wait goes to the owner's Inbox, whenever the Inbox runs, one look after it began (its row's
`since`): at the Mac he often answers in the session within seconds. A row whose `since` is older
than its wait (a merge, a task queued after a dropped one, the note of a task with no session),
or after the look's moment, goes at once. A question whose session no longer runs the task is
kept until a live session runs, so the look reads its thread and wakes that session before it
replaces the question (`replies.py`); a review stop keeps its round's question through session
changes. A note of the release before is kept until a session of its task read it (`old.act`).

A plan's wait whose summary changed is a new message. A pending plan message whose wait changed,
or a review stop's whose wait changed or ended, is sent again with its first payload and key, as
the Inbox may hold it with its receipt lost, then withdrawn (`Act.recover`); any other pending
message whose wait changed is forgotten. A question that the owner's unsent pick keeps on a wait
that still stands (`stands`, `unsent.py`) is kept while the look's wait of its key equals
`Entry.held`; any other wait withdraws it.
"""

from datetime import timedelta
from functools import partial

from msgspec.structs import replace

from lem.addons.inbox import old
from lem.addons.inbox.records import Act, Actions, Entry, Look, Wait

KEPT = frozenset((Act.keep, Act.retry))
type Edits = tuple[tuple[Entry, Act], ...]
# One look of the Inbox (`schedule.INTERVAL`, 10 s on 2026-11-25): a wait younger than it
# waits for the next look.
HOLD = timedelta(seconds=10)
NONE = timedelta(0)


def decide(look: Look, saved: tuple[Entry, ...]) -> Actions:
    """Keep a held answer intact, and send a wait that is one look old."""
    held_back = partial(old.act, look)
    acts = (held_back(entry) or action(look, entry) for entry in saved)
    edits = tuple(zip(saved, acts, strict=True))
    return Actions(
        forget=tuple(entry for entry, act in edits if act == Act.forget),
        withdraw=tuple(entry for entry, act in edits if act == Act.withdraw),
        retry=tuple(entry for entry, act in edits if act == Act.retry),
        recover=tuple(entry for entry, act in edits if act == Act.recover),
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
    """The Inbox runs: the phone's way to it is `lem doctor`'s row, not a reason to send
    nothing."""
    return look.door.running


def action(look: Look, entry: Entry) -> Act:
    """What one old entry needs, including replacement after a change of session."""
    key = entry.wait.key
    if key in look.held:
        return Act.keep
    wait = waiting(look, key)
    if entry.sent is None:
        return pending(look, entry, wait)
    if picked_keeps(entry, wait) or same(look, entry, wait):
        return Act.keep
    if not entry.wait.session and entry.wait.stop_round is None:
        return Act.forget
    return Act.withdraw if look.door.running else Act.keep


def waiting(look: Look, key: str) -> Wait | None:
    """The look's wait of the key `key`, if it has one."""
    return next((one for one in look.waits if one.key == key), None)


def picked_keeps(entry: Entry, wait: Wait | None) -> bool:
    """A question that the owner's unsent pick keeps (`Entry.held`) stays while the look's wait
    of its key is the one it was kept on; any other wait, or none, withdraws it."""
    return entry.held is not None and entry.held == wait


def stands(saved: Wait, wait: Wait | None) -> bool:
    """Whether the look's wait `wait` of a question asked on `saved` still asks what the
    question asked, so that the owner's unsent pick on it still fits: every field the same but
    the session, or a merge question whose pull request now conflicts (`conflicted`). A new
    `since`, review, tip, summary or stop round, or no wait at all, changed its words or its act."""
    if wait is None:
        return False
    return replace(wait, session=saved.session) == saved or conflicted(saved, wait)


def conflicted(saved: Wait, wait: Wait) -> bool:
    """A merge question whose look's wait is now a note at the same commit: the conflict of its
    pull request takes away its review and its session (`merges.review_of`, `source.wait_of`),
    and the merge still waits on the same `since` and tip."""
    if saved.kind != "merge" or not saved.asks or wait.asks:
        return False
    alike = replace(
        wait,
        session=saved.session,
        asks=saved.asks,
        review_digest=saved.review_digest,
    )
    return alike == saved


def same(look: Look, entry: Entry, wait: Wait | None) -> bool:
    """Keep a wait that matches; one whose row stays behind a note; and one whose question
    changed only its session, while the door is closed or no live session can take a reply
    (the new wait names none): so a question of a session that ended stays until a live
    session runs, and the look reads its thread before it replaces it (`replies.py`)."""
    saved = entry.wait
    if wait is None:
        return saved.key in look.behind
    if matches(saved, wait):
        return True
    if can_send(look) and wait.session is not None:
        return False
    return (
        saved.asks,
        saved.tip,
        saved.since,
        saved.review_digest,
        saved.summary_digest,
        saved.stop_round,
    ) == (
        wait.asks,
        wait.tip,
        wait.since,
        wait.review_digest,
        wait.summary_digest,
        wait.stop_round,
    )


def matches(saved: Wait, wait: Wait) -> bool:
    """A session change alone does not replace a review stop question or its pending send."""
    if saved.stop_round is not None:
        wait = replace(wait, session=saved.session)
    return saved == wait


def pending(look: Look, entry: Entry, wait: Wait | None) -> Act:
    """Retry a lost receipt with its original payload and key. Recover changed plans and
    changed or ended review stops, then withdraw them while the Inbox runs."""
    if entry.payload is None:
        return Act.forget
    if wait is not None and matches(entry.wait, wait):
        return Act.retry if can_send(look) else Act.keep
    if entry.wait.stop_round is not None or (
        wait is not None and entry.wait.kind == "plan"
    ):
        return Act.recover if can_send(look) else Act.keep
    return Act.forget
