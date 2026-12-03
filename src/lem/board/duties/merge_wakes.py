"""The wakes of the merge duty (`merge.py`): the sessions whose step the merge line waits for, each
woken once for the tip Lem proposed and the commit of origin's base, which the task's session acts
keep (`wakes.for_base`), so that a server that starts again sends no second wake.

- The owner's approval that stands and holds the front of the merge line, on a base that moved
  since its checks ran: its session rebases it and runs the checks on the new base. This holds
  also when a refusal for the base is kept and its session answered the wake of that refusal:
  the conflict duty leaves such a refusal to this duty (`conflict.refused`), so one duty sends
  each wake of an approval that stands. A wake for the same tip and base before the owner's
  approval (the read wake below) was not for it, so it counts only the wakes since then.
- While the base is at rest (no task holds the front, this server runs no merge, and no open
  task has a merge call on its way to the forge: an intent on record, or a call the forge's
  queue took), an open task whose merge waits for the merge agent's read of the base as it is
  now (`merging.merge_wait` gives `reads`), whose newest settled read of its tip on any base
  says merge, whose merge the landing rules give to the merge agent, and that has no hold: its
  session starts the read. A read made while the base is about to move goes stale. A refusal of
  the tip on record is the conflict duty's to wake, once after the refusal.
- An open task with no hold and no refusal of its tip on record, whose merge waits for its
  session (`merging.merge_wait` gives `relands`) because the read that counts names a gap a
  builder closes in a careful change (`merging.gap_of_session`), and whose read that counts was
  made on another base tree than origin's base as it is now: the gap was kept through the move
  (`kept_read.py`), and its session runs `lem land gap`, or waits for the gap's builder. It
  needs no rest of the base: the gap's builder reads no base.

The three wakes give the reason `refused`, whose answer with no refusal on record is `lem land
next SLUG`. A task whose next step is the owner's (a read kept on a moved base for his merge
among them), or that waits behind the front, gets no wake.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.owner import forge, merge_look
from lem.app.sessions import waking
from lem.board.duties import wakes
from lem.model.landing import merge_approval, merge_recheck, mergeread
from lem.model.owner import merging

if TYPE_CHECKING:
    from lem.app.owner.merge_bases import Bases
    from lem.board.duties.context import Duty
    from lem.model.owner.looks import MergeBasis
    from lem.records.record import Record

WHY = "refused"


@dataclass(frozen=True, kw_only=True, slots=True)
class Line:
    """One look at the merge line: the open tasks, the task that holds the front, the forge's
    last look, and each task's base."""

    opened: tuple[Record, ...]
    holder: str | None
    look: forge.Look
    bases: Bases

    def calls(self) -> bool:
        """Whether an open task has a merge call on its way to the forge, which moves the base
        when it merges: an intent on record, or a call the forge's queue took."""
        landings = (one.landing for one in self.opened if one.landing is not None)
        return any(
            landing.intent is not None or landing.accepted is not None
            for landing in landings
        )


def woken(duty: Duty, line: Line) -> None:
    """Wake each session whose step the merge line waits for, once for its tip and base."""
    running = duty.kept.running()
    rest = line.holder is None and not running and not line.calls()
    for record in line.opened:
        aim = owed(record, line, running, rest=rest)
        if aim is not None and not wakes.for_base(duty, record.task.slug, aim):
            wakes.aimed(duty, record.task.slug, aim)


def owed(
    record: Record, line: Line, running: frozenset[str], *, rest: bool
) -> waking.Aim | None:
    """The wake the task's session is owed now, for its proposed tip and origin's base; None
    when its next step is not its session's, while the forge calls it conflicting (the conflict
    duty's wake), or while this server runs its merge."""
    basis = line.bases.for_task(record)
    proposed = record.landing.proposed if record.landing else None
    slug = record.task.slug
    if proposed is None or basis.base is None:
        return None
    if slug in running or forge.conflicts(line.look, record):
        return None
    aim = waking.Aim(why=WHY, head=proposed.tip, base=basis.base)
    restood = stands(record, aim) if slug == line.holder else None
    if restood is not None:
        return restood
    if gaps(record, basis):
        return aim
    return aim if rest and reads(record, basis) else None


def stands(record: Record, aim: waking.Aim) -> waking.Aim | None:
    """The wake for `aim` of the owner's approval of the task that stands on a base that moved
    since its checks ran, so that its session rebases and runs the checks again, counted since
    his approval; None when no such approval stands."""
    landing = record.landing
    standing = merge_approval.stands(record).standing
    if landing is None or landing.phase != "open" or standing is None:
        return None
    if aim.base is None or not merge_recheck.moved(landing, aim.base):
        return None
    return aim.counted_from(standing.at)


def reads(record: Record, basis: MergeBasis) -> bool:
    """Whether the task's merge waits for the merge agent's read of the base as it is now,
    after its newest settled read of the tip said merge, for a merge that the landing rules
    give to the merge agent, with no hold and no refusal of the tip on record."""
    landing = record.landing
    if landing is None or refused(record) or record.task.hold is not None:
        return False
    look = merge_look.look(record, basis)
    newest = mergeread.latest(landing)
    return (
        merging.merge_wait(look) == "reads"
        and newest is not None
        and newest.verdict == "merge"
        and merging.owner_reason(look) is None
    )


def gaps(record: Record, basis: MergeBasis) -> bool:
    """Whether the task's merge waits for its session's gap, kept through a move of origin's
    base: the read that counts names a gap a builder closes (`merging.gap_of_session`, which
    makes the merge wait `relands`), and it was made on another base tree than the base as it
    is now, with no hold and no refusal of the tip on record."""
    if refused(record) or record.task.hold is not None:
        return False
    look = merge_look.look(record, basis)
    counted = merging.counted(look)
    return (
        counted is not None
        and counted.base_tree != basis.tree
        and merging.merge_wait(look) == merging.RELANDS
        and merging.gap_of_session(look)
    )


def refused(record: Record) -> bool:
    """Whether a refusal of the tip Lem proposed last is on record."""
    landing = record.landing
    kept = landing.refused if landing else None
    proposed = landing.proposed if landing else None
    return kept is not None and proposed is not None and kept.tip == proposed.tip
