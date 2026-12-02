"""A duty of the board server: the wakes a pull request owes its task's session (`wake …
merged`, `wake … conflict` and `wake … refused` of `serve.duties` on `main`).

- `merged`: the merge ended the task (`landed`, or `dropped` because its pull request was closed
  on the forge), its worktree is still there, and no session of it was woken or opened since it
  ended: one wake, so that its session cleans up; with no live session the wake opens one. A
  task whose cleanup the server takes (`clean_taken.py`) gets no wake while that cleanup is
  due, and after it only a session that still lives gets one, for its own part.
- `conflict`: the forge's last look calls the pull request conflicting at the head Lem proposed
  last, and no session was woken or opened for a conflict since that proposal: one wake for each
  head. After another task's merge, an open task with no conflict waits as it is (the owner's
  ruling "After a merge, Lem repairs only a pull request with a conflict").
- `refused`: a merge of the tip Lem proposed last was refused, the merge agent's, or the owner's
  because the base moved (Lem's refusal of kind `base`), and no session was woken or opened
  since the refusal. A refusal whose owner's approval stands is the merge duty's to wake, once
  for each tip and base while the task holds the front of the merge line (`merge_wakes.py`), so
  that one duty sends each wake of an approval that stands.

The owner's approval that stands waits for the `conflict` wake while another task holds the
front of the merge line (`model/landing/merge_front.py`), and gets it once it holds the front: a
conflict round runs the checks on the new base, and that run waits its turn.

A task two releases back gets no wake but the one after its merge: its pull request is still
watched, and its session waits for the owner's drop or resume. A task the owner parked gets no
wake (`model/landing/taker.py`): its landing waits for his resume.
"""

from typing import TYPE_CHECKING

from lem.app.landing import clean_taken, merged
from lem.app.owner import forge, releases
from lem.app.sessions import waking
from lem.board.duties import forge_look, wakes
from lem.model.landing import merge_front, merge_standing, taker
from lem.records.holds import ReleaseHold
from lem.store import survey
from lem.store.retention.fold import last_state_of, past_of

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.records.base import Slug
    from lem.records.record import Record


def tick(duty: Duty) -> None:
    """Wake each task whose pull request owes its session a wake."""
    look = forge_look.current(duty)
    records, _ = survey.records(duty.state)
    stopped = releases.with_stops(records)
    holder = merge_front.front(stopped)
    for record in stopped:
        if ended(record):
            cleaned(duty, record)
        elif watched(record, holder) and not conflicted(duty, record, look):
            refused(duty, record)


def watched(record: Record, holder: Slug | None) -> bool:
    """Whether the task is open and its session may be woken: not two releases back, not
    parked, and not an approval of the owner's that waits while another task (`holder`) holds
    the front of the merge line, as its run on the moved base waits."""
    task = record.task
    stops = isinstance(task.hold, ReleaseHold) or taker.held(record)
    if task.status != "open" or stops:
        return False
    return holder in {None, task.slug} or not merge_front.waits(record)


def ended(record: Record) -> bool:
    """Whether the merge ended the task: it landed, or the forge closed its pull request."""
    status = record.task.status
    if status == "landed":
        return True
    last = last_state_of(past_of(record), record.journal)
    line = (last.line or "") if last else ""
    return status == "dropped" and line.startswith(merged.CLOSED)


def cleaned(duty: Duty, record: Record) -> None:
    """Wake the ended task once while its worktree stays, so that its session cleans up; a
    task whose cleanup the server takes, only after that cleanup and only in a session that
    still lives, for its own part, and none while the cleanup is due; a parked task, none."""
    slug = record.task.slug
    if taker.held(record) or clean_taken.due(duty.state, record):
        return
    landing = record.landing
    ended = landing is not None and landing.phase == "ended"
    if ended and clean_taken.takes(duty.state, record):
        if not waking.carried(duty.here, slug, duty.now):
            return
    elif duty.here.worktree(slug) is None:
        return
    if not wakes.after_end(duty, slug):
        wakes.woken(duty, slug, "merged")


def conflicted(duty: Duty, record: Record, look: forge.Look) -> bool:
    """Wake the task for a conflict at the proposed head, once for that proposal; whether the
    forge calls it conflicting there."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if proposed is None or not forge.conflicts(look, record):
        return False
    slug = record.task.slug
    if not wakes.since(duty, slug, proposed.at, ("conflict",)):
        wakes.woken(duty, slug, "conflict", proposed.tip)
    return True


def refused(duty: Duty, record: Record) -> None:
    """Wake the task once after a refused merge of the proposed tip that its session answers,
    but the refusal of an approval that stands, which the merge duty wakes."""
    landing = record.landing
    refusal = landing.refused if landing else None
    slug = record.task.slug
    if refusal is None or not answered_by_session(record):
        return
    if merge_standing.standing_of(record) is not None:
        return
    if not wakes.since(duty, slug, refusal.at):
        wakes.woken(duty, slug, "refused")


def answered_by_session(record: Record) -> bool:
    """Whether the refusal on record is of the tip Lem proposed last, and the merge agent's,
    or Lem's refusal of the owner's merge because the base moved."""
    landing = record.landing
    refusal = landing.refused if landing else None
    proposed = landing.proposed if landing else None
    if refusal is None or proposed is None or refusal.tip != proposed.tip:
        return False
    moved = refusal.source == "lem" and refusal.kind == "base"
    return refusal.by == "merger" or moved
