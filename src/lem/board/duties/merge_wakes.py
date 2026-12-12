"""The wakes of the merge duty (`merge.py`): the session of an open task whose due step is its own
and free to run, woken once for the tip Lem proposed and the commit of origin's base, which the
task's session acts keep (`wakes.for_base`), so that a server that starts again sends no second
wake.

The step and who takes it come from the rule the board reads for its rows (`model/owner/due.py`
with `model/landing/taker.py`), over the record and the basis of the tick, with the front of every
task's record: only a step whose actor is the session gets a wake, and a rest (`taker.RESTS`) has
no actor, so the gap's `wait` while its builder works, the wait behind the front, the server's
merge and the owner's merge or answer get none. A step that is the session's is free when:

- no hold stands on the task, no builder span of the task is open (`Task.spans`), and this server
  runs no merge of it;
- the forge does not call it conflicting, which is the conflict duty's wake;
- the refusal of the proposed tip on record, if any, is not one that the conflict duty wakes once
  after the refusal (`conflict.answered_by_session`, with no approval of the owner's that stands):
  that wake names no head and no base, so `wakes.for_base` could not count it here;
- the newest start of the merge agent on the proposed tip and the base as it is now
  (`dispatches.current`) has a settled read on record that names it (`mergeread.settled`), or
  there is none: a refused first reply names it too, and the agent starts again on the same brief;
- for the merge agent's read (`merge-review`), the base is at rest for the task: no task but
  itself holds the front of the merge line, this server runs no merge, and no other open task has
  a merge call on its way to the forge (an intent on record, or a call the forge's queue took). A
  read made while the base is about to move goes stale.

The owner's approval that stands, on a base that moved since its checks ran, gives its session the
recheck (it rebases and runs the checks on the new base); its wake counts only the wakes since his
approval, since a wake for the same tip and base before it (a read's) was not for it. Each wake
gives the reason `refused`, whose answer with no refusal on record is `lem land next SLUG`. Before
the send, a task whose session's turn runs now waits for a later tick (`wakes.turning`); when the
session's signs do not read, the wake goes. The server never rebases and never runs the checks.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.owner import forge, merge_look
from lem.app.sessions import waking
from lem.board.duties import conflict, wakes
from lem.model.landing import (
    dispatches,
    merge_approval,
    merge_recheck,
    mergeread,
    taker,
)
from lem.model.owner import due

if TYPE_CHECKING:
    from lem.app.owner.merge_bases import Bases
    from lem.board.duties.context import Duty
    from lem.model.landing.world import Due
    from lem.model.owner.looks import MergeBasis
    from lem.records.record import Record

WHY = "refused"
# The span of a builder of the task, which is a job of the task while it is open.
BUILDER = "builder"


@dataclass(frozen=True, kw_only=True, slots=True)
class Line:
    """One look at the merge line: the open tasks, the task that holds the front, the forge's
    last look, and each task's base."""

    opened: tuple[Record, ...]
    holder: str | None
    look: forge.Look
    bases: Bases

    def calls(self, but: str | None = None) -> bool:
        """Whether an open task but `but` has a merge call on its way to the forge, which moves
        the base when it merges: an intent on record, or a call the forge's queue took."""
        landings = (
            one.landing
            for one in self.opened
            if one.landing is not None and one.task.slug != but
        )
        return any(
            landing.intent is not None or landing.accepted is not None
            for landing in landings
        )

    def rests(self, slug: str, running: frozenset[str]) -> bool:
        """Whether origin's base is at rest for the task `slug`: no task but itself holds the
        front, this server runs no merge, and no other open task has a merge call on its way
        to the forge."""
        front = self.holder is None or self.holder == slug
        return front and not running and not self.calls(but=slug)


def woken(duty: Duty, line: Line) -> None:
    """Wake each session whose own step is free to run, once for its tip and base, when no turn
    of it runs now."""
    running = duty.kept.running()
    for record in line.opened:
        slug = record.task.slug
        aim = owed(record, line, running)
        if aim is None or wakes.for_base(duty, slug, aim):
            continue
        if not wakes.turning(duty, slug):
            wakes.aimed(duty, slug, aim)


def owed(record: Record, line: Line, running: frozenset[str]) -> waking.Aim | None:
    """The wake the task's session is owed now, for its proposed tip and origin's base; None
    when its due step is not its session's, is a rest, or is not free to run."""
    basis = line.bases.for_task(record)
    proposed = record.landing.proposed if record.landing else None
    if proposed is None or basis.base is None:
        return None
    if busy(record, line, running) or dispatched(record, basis.base):
        return None
    step = own_step(record, basis)
    if step is None or unrested(step, line, record.task.slug, running):
        return None
    aim = waking.Aim(why=WHY, head=proposed.tip, base=basis.base)
    return stands(record, aim) or aim


def busy(record: Record, line: Line, running: frozenset[str]) -> bool:
    """Whether the task's step cannot run now whoever's it is: a hold stands, a builder of the
    task is at work, this server runs its merge, the forge calls it conflicting, or its refusal
    on record is the conflict duty's to wake."""
    task = record.task
    if task.hold is not None or building(record) or task.slug in running:
        return True
    return forge.conflicts(line.look, record) or woken_by_conflict(record)


def building(record: Record) -> bool:
    """Whether a builder span of the task is open: a builder of the task is at work."""
    named = (span for span in record.task.spans if span.name == BUILDER)
    return any(span.end is None for span in named)


def unrested(step: Due, line: Line, slug: str, running: frozenset[str]) -> bool:
    """Whether `step` is the merge agent's read while origin's base is not at rest for the
    task `slug`: a read made while the base is about to move goes stale."""
    reading = step.step == due.READS.step
    return reading and not line.rests(slug, running)


def woken_by_conflict(record: Record) -> bool:
    """Whether the refusal of the proposed tip on record is one the conflict duty wakes once
    after the refusal (`conflict.refused`): the merge agent's, or Lem's refusal of the owner's
    merge because the base moved, with no approval of the owner's that stands."""
    if not conflict.answered_by_session(record):
        return False
    return merge_approval.stands(record).standing is None


def dispatched(record: Record, base: str) -> bool:
    """Whether a merge agent started on the proposed tip and `base` has not answered: its
    newest start there has no settled read on record that names it."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if landing is None or proposed is None:
        return False
    start = dispatches.current(landing, proposed.tip, base)
    if start is None:
        return False
    answers = (read for read in landing.reads if read.dispatch == start.number)
    return not any(mergeread.settled(read) for read in answers)


def own_step(record: Record, basis: MergeBasis) -> Due | None:
    """The task's due step when its session takes it, by the board's rule of who takes the due
    step; None when it is a rest, or the server's or the owner's."""
    look = merge_look.look(record, basis)
    found = due.due_of(look)
    actor = taker.actor(record, found, due.facts_of(look))
    return found if actor == taker.SESSION else None


def reads(record: Record, basis: MergeBasis) -> bool:
    """Whether the task's due step is the merge agent's read of the base as it is now, its
    session's to start."""
    found = own_step(record, basis)
    return found is not None and found.step == due.READS.step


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
