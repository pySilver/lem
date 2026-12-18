"""Wake an open task once per proposed tip and base when the session owns the next step
(`model/owner/due.py`). Count recorded acts across restarts. Leave conflicts and refusals
without standing approval that `conflict.answered_by_session` takes to that duty.

Wait out holds, builders, merges and unanswered reads on this tip and base. Before a merge
review, wait for a quiet base: another task at the front or a merge on its way could make the
read stale. A server round at the front needs no wake until a stop gives it back.

For a recheck the session owes on a standing approval count only wakes since approval. An
earlier read can have the same tip and base. Send `refused` so the session asks for its next
step. Defer a busy turn but send if its signs do not read.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.owner import forge, merge_look
from lem.app.sessions import waking
from lem.board.duties import conflict, wakes
from lem.model.landing import jobs, merge_approval, merge_recheck, taker
from lem.model.owner import due

if TYPE_CHECKING:
    from lem.app.owner.merge_bases import Bases
    from lem.board.duties.context import Duty
    from lem.model.landing.world import Due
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
    if busy(record, line, running) or jobs.dispatched(record, basis.base):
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
    if task.hold is not None or jobs.building(record) or task.slug in running:
        return True
    return forge.conflicts(line.look, record) or woken_by_conflict(record)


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
    since its checks ran, where its session takes the `start` (`own_step`), so that it rebases
    and runs the checks again, counted since his approval; None when no such approval stands."""
    landing = record.landing
    standing = merge_approval.stands(record).standing
    if landing is None or landing.phase != "open" or standing is None:
        return None
    if aim.base is None or not merge_recheck.moved(landing, aim.base):
        return None
    return aim.counted_from(standing.at)
