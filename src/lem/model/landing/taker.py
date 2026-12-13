"""Who takes the due step of a landing: the board's server, the task's session, or the owner (the
plan's step 5, 2026-12-01: "one rule for the due step and who takes it").

- `merged`: the server (its forge duty).
- `merge`: the server for the merge agent's read or the owner's merge that stands, else the
  owner, for his word; the session while a merge call of the merge agent is on record, which its
  `lem land merge` reconciles first.
- `clean`: the server for a landed task with no hold, no ticket, and no feature or part of one;
  else the session.
- `start`, `base`, `checks`, `explainer` and `propose` of the front's run on a moved base: the
  server for the task at the front of the merge line, by the rule of `front_round.py`, until a
  stop line of its run gives the round back; else the session.
- each other step: the session; a rest (`wait`, `done`, `none`): nobody.

A task the owner parked (`Parked`, which a release before wrote, over a landing that a block
kept still) has its due step, and nobody takes it until his resume. The step comes from `phases.py`:
with the world for `lem land next`, or from the record and the last look for the board
(`model/owner/due.py`), which reads no git; a landing that prepares has a step there that only the
world names, and each such step is the session's, but the record's row of a round that the
server's run opened (`record_step.py`). `lem land next`, the board's rows, the server's merge and
cleanup and the wake of a cleanup read this rule.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import front_round
from lem.records.base import Frozen
from lem.records.holds import Parked

if TYPE_CHECKING:
    from lem.model.landing.world import Actor, Due
    from lem.records.record import Record

SERVER: Actor = "server"
SESSION: Actor = "session"
OWNER: Actor = "owner"
RESTS = frozenset(("wait", "done", "none"))


class Facts(Frozen, frozen=True, kw_only=True):
    """What the rule reads beside the record and the step, which its caller gathers: whether a
    part names the task (a feature), and what the rule of the front's run reads
    (`front_round.Seen`: the task at the front, origin's base, who lands, the proof of the same
    change, the page that stands), none of it where the caller gathered none."""

    feature: bool = False
    front: front_round.Seen = front_round.Seen()


def held(record: Record) -> bool:
    """Whether the owner parked the task: its landing waits for his resume."""
    return isinstance(record.task.hold, Parked)


def actor(record: Record, due: Due | None, facts: Facts) -> Actor | None:
    """Who takes the due step `due` of the task of `record`: None for a rest and for a parked
    task; `due` None is a step of a landing that prepares that the record alone does not name,
    which is the session's."""
    if held(record):
        return None
    if due is None:
        return SESSION
    return None if due.step in RESTS else stepped(record, due, facts)


def stepped(record: Record, due: Due, facts: Facts) -> Actor:
    """Who takes the step `due`, which is no rest: the steps of the front's run that the
    server takes (`front_round.takes`) among them."""
    step = due.step
    if step == "merged":
        return SERVER
    if step == "merge":
        return merger(record, due)
    if front_round.takes(record, step, facts.front):
        return SERVER
    server = step == "clean" and cleans(record, feature=facts.feature)
    return SERVER if server else SESSION


def merger(record: Record, due: Due) -> Actor:
    """Who takes a due merge: the owner for his word; the server for the merge agent's read or
    his merge that stands; the session while a merge call is on record, which its `lem land
    merge` reconciles first (the server's merge waits for no call on record)."""
    if due.by != "merger" and not due.standing:
        return OWNER
    landing = record.landing
    called = landing is not None and landing.intent is not None
    return SESSION if called else SERVER


def taken(record: Record, due: Due, facts: Facts) -> Due:
    """The due step with who takes it."""
    return replace(due, actor=actor(record, due, facts))


def cleans(record: Record, *, feature: bool) -> bool:
    """Whether the server takes the task's cleanup, done or due: a landed task with no hold, no
    tracker ticket, and that is no feature (`feature`) and no part of one."""
    task = record.task
    if task.status != "landed" or task.hold is not None or record.landing is None:
        return False
    return task.ticket is None and not task.part_of and not feature
