"""A duty of the board server: the merges `merging.merge_wait` gives the server. The merge agent
only writes its review; the server runs the merge under the command's own rules, an owner's
approval that stands after a moved base included.

`front.py` takes the front task's run on a moved base first, and while a task holds the front,
no other task merges. A conflict is the session's, and a merge already running or on its way to
the forge is waited out. A merge that failed waits `memory.RETRY` unless the tip or the read
changes.

The duty wakes an open task once per tip and base when its next step is its session's and free
to run (`merge_wakes.py`).
"""

from typing import TYPE_CHECKING

from lem.app.owner import forge, merge_look
from lem.board.duties import forge_look, front, merge_order, merge_run, merge_wakes
from lem.model.landing import merge_approval, merge_front, mergeread
from lem.records.holds import Parked, ReleaseHold

if TYPE_CHECKING:
    from collections.abc import Collection

    from lem.board.duties.context import Duty
    from lem.board.duties.memory import Key
    from lem.records.landing.merge import Merger
    from lem.records.record import Record


def tick(duty: Duty) -> None:
    """Start the run of the front of the merge line on a moved base and wake each session whose
    run there stopped (`front.py`), then the next merge, the front's alone while a task holds
    the front of the merge line, and wake the sessions whose step the merge line waits for."""
    line = looked(duty)
    front.tick(duty, line)
    if not duty.kept.running():
        for record in merge_order.ordered(line.bases, tried(duty, line), line.holder):
            if start(duty, record, line.look, line.bases.for_task(record)):
                break
    merge_wakes.woken(duty, line)


def tried(duty: Duty, line: merge_wakes.Line) -> tuple[Record, ...]:
    """The open tasks whose next attempt does not wait for the retry of a failed merge."""
    may_try = duty.kept.due
    now = duty.now
    return tuple(one for one in line.opened if may_try(key_of(one), now))


def looked(duty: Duty) -> merge_wakes.Line:
    """The open tasks, the task that holds the front of the merge line, read from every
    task's record (`merge_front.front`), the forge's last look, and each task's base, whose
    basis judges the front from every task's record too, so that a task in its run on the
    moved base holds it for the open ones."""
    every = duty.every()
    opened = tuple(record for record in every if record.task.status == "open")
    bases = merge_look.bases_of(duty.here, every)
    return merge_wakes.Line(
        opened=opened,
        holder=merge_front.front(every, land=bases.land),
        look=forge_look.current(duty),
        bases=bases,
    )


def start(
    duty: Duty, record: Record, look: forge.Look, basis: merge_look.MergeBasis
) -> bool:
    """Start this task when the server owns its merge."""
    running = duty.kept.running()
    by = merger_of(record, look, running, basis)
    return by is not None and merge_run.started(duty, record, by, key_of(record))


def merger_of(
    record: Record,
    look: forge.Look,
    running: Collection[str],
    basis: merge_look.MergeBasis = merge_look.UNKNOWN,
) -> Merger | None:
    """Who the server merges the task for now: the owner, whose merge stands, or the merge
    agent; None when its merge is not the server's to make now."""
    landing = record.landing
    if landing is None or landing.phase != "open":
        return None
    if not merge_look.server_merges(record, basis):
        return None
    waits = landing.intent is not None or landing.accepted is not None
    held = isinstance(record.task.hold, Parked | ReleaseHold)
    if waits or held or record.task.slug in running or forge.conflicts(look, record):
        return None
    return "merger" if merge_approval.stands(record).standing is None else "owner"


def key_of(record: Record) -> Key:
    """What a failed merge waits under: the task, the tip Lem proposed, and the moment of the
    newest read of it, so that a new proposal or a new read tries at once."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    read = mergeread.latest(landing) if landing else None
    tip = proposed.tip if proposed else ""
    at = read.at.isoformat() if read else ""
    return ("merge", record.task.slug, tip, at)
