"""The question Lem sent to the owner's Inbox for one act in his name, read from the board's record
of the Inbox (`records.Record`), so that his reply proves only the act Lem asked him about
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 1; criterion 4,
decision 30). The command line reads it and passes it to the app, which imports no add-on.

- A merge: the entry of kind `merge` for the task whose `wait.tip` is the tip the call merges.
  No compare of `wait.review_digest`: a newer read withdraws the old entry, which then leaves the
  record (`delivery.withdraw`), and no fresh read of the merge agent runs while his merge waits.
  His Repair on that question is a pick of the same question.
- The question of what to repair, after his Repair with no note: the entry of kind `merge` for
  the task at the tip of his repair whose key is the question's own (`merges.repair_key`), which
  the merge question never has
  (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, decision 10 of the task).
- The review's stop: the entry of kind `blocked` (a review stop's row keeps that kind,
  `source.wait_of`) whose `wait.stop_round` is the round the call answers.
- A breaker: the entry of kind `breaker` for the task.

An entry counts only once the Inbox took its message (`sent`) with its thread; with none, or with
more than one that fits, there is no question his reply can answer, and the proof is refused.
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


def merge_put(state: Path, slug: str, tip: str) -> Put | None:
    """Lem's merge question of the task `slug` at the tip `tip`."""
    return put_of(state, slug, partial(merge_at, tip))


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
