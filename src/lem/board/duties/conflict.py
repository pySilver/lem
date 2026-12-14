"""A duty of the board server: the wakes a pull request owes its task's session (`wake …
merged`, `wake … conflict` and `wake … refused` of `serve.duties` on `main`).

- `merged`: the merge ended the task (`landed`, or `dropped` because its pull request was closed
  on the forge), its worktree is still there, and no session of it was woken or opened since it
  ended: one wake, so that its session cleans up; with no live session the wake opens one. A
  task whose cleanup the server takes (`clean_taken.py`) gets no wake while that cleanup is
  due, and after it only a session that still lives gets one, for its own part.
- `conflict`: the forge's last look calls the pull request conflicting at the head Lem proposed
  last, and no session was woken or opened for a conflict since that proposal, or since the
  owner's repair of that head at the merge call ended with no commit: one wake for each head,
  and one more after each such end, since the repair refused the round of the conflict while it
  ran (`model/landing/start_said.py`, `repairing`); none while it runs. After another task's
  merge, an open task with no conflict waits as it is (the owner's ruling "After a merge, Lem
  repairs only a pull request with a conflict").
- `refused`: a merge of the tip Lem proposed last was refused, the merge agent's, or the owner's
  because the base moved (Lem's refusal of kind `base`), and no session was woken or opened
  since the refusal. A refusal whose owner's approval stands is the merge duty's to wake, once
  for each tip and base while the task holds the front of the merge line (`merge_wakes.py`), so
  that one duty sends each wake of an approval that stands.

A task whose authority waits in the merge line (the owner's approval that stands, or the merge
agent's read that says merge) waits for the `conflict` wake while another task holds the front
of the merge line (`model/landing/merge_front.py`), and gets it once it holds the front: a
conflict round runs the checks on the new base, and that run waits its turn. The task at the
front gets no `conflict` wake here while its next round on the moved base is the board server's
(`front_round.claims`): the server's run meets the conflict, and the front duty wakes the session
once for it with the same reason, head and moment, which this duty's count finds (`front.py`).
"""

import functools
from typing import TYPE_CHECKING

from lem.app.landing import clean_taken, merged
from lem.app.owner import forge, merge_look
from lem.app.sessions import seen, waking
from lem.board.duties import forge_look, wakes
from lem.model.landing import front_round, merge_approval, merge_front, owner_repair
from lem.store.retention.fold import last_state_of, past_of

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.board.duties.context import Duty
    from lem.model.landing.front_authority import Land
    from lem.records.base import Moment, Slug
    from lem.records.landing.record import Landing
    from lem.records.record import Record


def tick(duty: Duty) -> None:
    """Wake each task whose pull request owes its session a wake. The terminal is read once
    for the tick, at the first task whose cleanup the server took and whose wake is not on
    record, and that read serves every such task of the tick; a wake reads it again at its
    send (`waking.sent`)."""
    look = forge_look.current(duty)
    records, _ = duty.records()
    may_wake = watcher(duty, records)
    shown = functools.cache(functools.partial(seen.look, duty.here))
    for record in records:
        if ended(record):
            cleaned(duty, record, shown)
        elif may_wake(record) and not conflicted(duty, record, look):
            refused(duty, record)


def watcher(duty: Duty, records: tuple[Record, ...]) -> Callable[[Record], bool]:
    """Whether each task may be woken (`watched`), with the front of the merge line of
    `records`, who lands as the settings give it, and whether a part names the task at the
    front."""
    land = merge_look.land_of(duty.here, records)
    holder = merge_front.front(records, land=land)
    state = duty.state
    feature = any(
        clean_taken.facts(state, one).feature
        for one in records
        if one.task.slug == holder
    )
    return functools.partial(watched, holder=holder, land=land, feature=feature)


def watched(
    record: Record, holder: Slug | None, land: Land = None, *, feature: bool = False
) -> bool:
    """Whether the task is open and its session may be woken: not a task whose authority (the
    owner's approval, or the merge agent's read that says merge) waits while another task
    (`holder`) holds the front of the merge line, as its run on the moved base waits, and not
    the task at the front while its next round on the moved base is the board server's
    (`front_round.claims`, with `feature`, whether a part names that task), whose run meets
    the conflict first and wakes the session once for it (`front.py`); `land` is who lands,
    as the settings give it."""
    task = record.task
    if task.status != "open":
        return False
    if holder is None:
        return True
    if holder == task.slug:
        return not front_round.claims(record, land, feature=feature)
    return not merge_front.waits(record, land=land)


def ended(record: Record) -> bool:
    """Whether the merge ended the task: it landed, or the forge closed its pull request."""
    status = record.task.status
    if status == "landed":
        return True
    last = last_state_of(past_of(record), record.journal)
    line = (last.line or "") if last else ""
    return status == "dropped" and line.startswith(merged.CLOSED)


def cleaned(duty: Duty, record: Record, shown: Callable[[], seen.Seen]) -> None:
    """Wake the ended task once while its worktree stays, so that its session cleans up; a
    task whose cleanup the server takes, only after that cleanup and only in a session that
    still lives, for its own part, and none while the cleanup is due. Its acts are read before
    the look at the terminal (`shown`, the tick's one read), so a task whose wake is on record
    costs no look, and once more after it, so a wake that lands during the look (an Inbox
    reply's) still stops this one."""
    slug = record.task.slug
    if clean_taken.due(duty.state, record):
        return
    landing = record.landing
    ended = landing is not None and landing.phase == "ended"
    if ended and clean_taken.takes(duty.state, record):
        if wakes.after_end(duty, slug):
            return
        if not waking.carried(duty.here, slug, duty.now, shown()):
            return
    elif duty.here.worktree(slug) is None:
        return
    if not wakes.after_end(duty, slug):
        wakes.woken(duty, slug, "merged")


def conflicted(duty: Duty, record: Record, look: forge.Look) -> bool:
    """Wake the task for a conflict at the proposed head, once for that proposal and once
    more after each end with no commit of the owner's repair of that head, whose run refused
    the round of the conflict (`start_said.repairing`); none while that repair runs. Whether
    the forge calls it conflicting there."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if landing is None or proposed is None or not forge.conflicts(look, record):
        return False
    if owner_repair.running(landing) is not None:
        return True
    since = conflict_since(landing, proposed.at)
    slug = record.task.slug
    if not wakes.since(duty, slug, since, ("conflict",)):
        aim = waking.Aim(why="conflict", head=proposed.tip, since=since)
        wakes.aimed(duty, slug, aim)
    return True


def conflict_since(landing: Landing, proposed: Moment) -> Moment:
    """The moment from which a conflict wake of the proposed head counts: its proposal at
    `proposed`, or the later end with no commit of the owner's repair of that head."""
    gone = owner_repair.ended(landing)
    if gone is None or gone.ended is None:
        return proposed
    return max(proposed, gone.ended.at)


def refused(duty: Duty, record: Record) -> None:
    """Wake the task once after a refused merge of the proposed tip that its session answers,
    but the refusal of an approval that stands, which the merge duty wakes."""
    landing = record.landing
    refusal = landing.refused if landing else None
    slug = record.task.slug
    if refusal is None or not answered_by_session(record):
        return
    if merge_approval.stands(record).standing is not None:
        return
    if not wakes.since(duty, slug, refusal.at):
        wakes.aimed(duty, slug, waking.Aim(why="refused", since=refusal.at))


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
