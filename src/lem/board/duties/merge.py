"""A duty of the board server: the merges that are the server's to make (`merge … merger` and
`merge … owner` of `serve.duties` on `main`; the owner's ruling "The board's server runs the
merge agent's merge, and the agent only writes its review").

An open task whose merge waits for the server (`merging.merge_wait` gives `merges`: the merge
agent's review of the proposed tip says `merge`, calls nobody and asks no new round, for a
request the merge agent may merge; or the owner's merge that a moved base refused stands
through the rebase and checks) is merged by the server, as `lem land merge SLUG --by
merger|owner --via server [--standing]` does: the merge's own rules stay the gate, and the server
only runs it. Never while the forge calls the request conflicting (its session brings it onto
the base first), while a merge call waits on the forge, or while this server runs its merge. A
merge that failed waits `memory.RETRY` for the same tip and the same newest read; a new read or
a new proposal makes a new try at the next tick.

While a task holds the front of the merge line (`model/landing/merge_front.py`: a task in its
run on the moved base or open after it ended green, else the oldest first authority, the owner's
approval or the merge agent's read that says merge, that still waits in the line), the server
starts no merge of another task. Before its merges, the server's front duty (`front.py`) takes
that task's run on a moved base itself, as a process of its own that rebases it, runs the checks
once and proposes it again, and wakes its session only when that run stops; where the rule leaves
that run to the session (an approval of the release before, a changed test, his careful word),
it wakes the session of that task alone for it. When the task merges or leaves the front, the
next one holds it. Beside that, it wakes the session of
each open task whose due step is its session's and free to run, once for its tip and base
(`merge_wakes.py`): no hold, no builder of the task at work, no merge agent of the tip on the
base as it is now that has not answered, and, for the merge agent's read, a base at rest for
that task.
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
