"""Wake a task's session once for work its pull request leaves it.

After a merge or a close, wake for cleanup while the worktree remains. When the server takes
cleanup, wake only a live session after it ends. For a conflict at the proposed head, wake once
per proposal and again after an owner's repair ends without a commit: the repair held off the
conflict round while it ran.

An approved task waits its turn on a moved base. When the server owns the front round,
`front.py` wakes for its conflict. Leave a refusal with standing approval to `merge_wakes.py`.
Otherwise wake once after a refused agent merge or an owner's merge refused for a moved base.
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
    """Wake only an open task free to take its conflict round. A task with authority waits behind
    `holder`. At the front, let the server's own run meet the conflict and wake the session once
    (`front_round.claims`, `front.py`).
    """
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
    """Wake once for cleanup while the worktree stays. After server cleanup wake only a live
    session. Check acts before the terminal read to spare a look and again after it to catch a
    wake that arrived meanwhile.
    """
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
