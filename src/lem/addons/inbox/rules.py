"""What to send, keep, forget, retry, recover or withdraw on one look.

What waits for the owner goes to his Inbox once the Inbox runs, with a tailnet address or none:
a question goes to the Inbox of this Mac whenever it runs, and `lem doctor` warns when the phone
cannot reach it (criterion 10 of `docs/plans/2026-12-04-questions-on-plannotator.md`). A wait
goes one look after it began (its row's `since`), not in the look that first sees it: at the Mac
he often answers in the session within seconds, and a wait that ended then never reaches the
phone. A row whose `since` is older than its wait goes in
the first look that sees it: a merge, whose row carries the task's moment until a merge call
(`model/owner/merges.py`), a task queued after a dropped one, and the note of a task with no
session or a stopped one (`model/owner/need.py`). A `since` after the look's
moment, which only another clock writes, goes at once too.

A question whose session no longer runs the task is kept until a live session runs: its row
stays behind a note (no session of the task runs, or one is still opening), or its wait names no
session that could take a reply. So the look reads its thread and wakes that session before the
question is replaced (`replies.py`). A review stop keeps the question of its round through
session changes, including when it went with no session. The look can read a reply that comes
after a new session opens, while the same question still waits.

A note of the release before for the interview's or the criteria's hold, which this release no
longer sends, is kept until a session of its task read it (`old.act`): only then is it
withdrawn, so his answer there is never withdrawn unread ("A wait from the release before").

A plan's wait whose summary changed is a new message (`Wait.summary_digest`): the old one is
withdrawn and the new one sent. A pending plan message whose wait changed is not forgotten, as
the Inbox may hold it with its receipt lost: it is sent again with its first payload and key,
which gives the first message when the Inbox took it, that message is withdrawn and the new wait
sent (`Act.recover`; criterion 5 of `docs/plans/2026-12-07-change-ask-five-gaps.md`, decision 11
of its task). A review stop question takes the same recovery path if the wait changed or ended.
A pending message of any other kind whose wait changed is forgotten.

A question that the owner's unsent pick keeps on a wait that still stands (`stands`, `unsent.py`)
is kept while the look's wait of its key is the one it was kept on (`Entry.held`); any other
wait withdraws it again, and its pick no longer fits.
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
    `since`, review, tip, summary or stop round, or no wait at all, changed its words or its act
    (`docs/plans/2026-12-18-unsent-pick-blocks-withdrawal.md`, questions 4 and 8)."""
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
