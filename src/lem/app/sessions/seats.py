"""The seat a task's role takes, the fallback that stands in when its agent gives an error, and
the owner's go on (`project.cmd_seat`, `cmd_seat_failed` and `cmd_seat_again` on `main`).

Every stage that opens a seat's agent takes it from `lem seat show`: the fallback while it stands
in for the task, else the seat the settings name. When a stage sees one of the four errors of a
seat's agent (the program is not on the Mac, no login, no tokens, an unknown model; a slow agent
is none), `lem seat failed` alone decides, in the record's own lock: the fallback stands in for
that seat until the task ends or the owner's go on, and the pull request says so; or, when the
fallback is off, is the seat that failed, or may not sit there, the task is blocked with the
seat named. `lem seat again` clears that block and ends each stand-in of its seat, so that the
seat the settings name opens again.

The brainstorm has no stand-in record: `lem seat show SLUG brainstorm` gives its seat with the
fallback that may open it in its place by the same rule, or none, and the stage that opens it
logs which seat ran as a decision of Lem's.
"""

from functools import partial
from typing import TYPE_CHECKING, Literal

import msgspec
from msgspec.structs import replace

from lem.adapters import builder_definition
from lem.app.sessions import seat_lines, seating
from lem.kernel.errors import Refusal
from lem.records.journal.task import StateNoted
from lem.records.work import WORKER_SEATS
from lem.settings.places import DEFAULT
from lem.settings.seats import rule
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.records.task import Task
    from lem.records.work import StandIn

# The statuses of a task that ended: no seat of it runs any more.
ENDED = frozenset(("landed", "answered", "dropped"))


def standing(record: Record, role: str) -> StandIn | None:
    """The stand-in that holds `role` for the task: its newest with no go on since."""
    held = [one for one in every_stand_in(record.task) if one.seat == role]
    newest = held[-1] if held else None
    return newest if newest and newest.again is None and newest.took else None


def shown(here: Here, slug: str, role: seating.Role) -> seating.Shown:
    """The seat in use for the task's role: the fallback while it stands in, else the
    settings'."""
    return effective(
        tasks.read(here.where.state, slug), role, here.where.checkout, here.home
    )


def effective(
    record: Record, role: seating.Role, checkout: Path, home: Path | None = None
) -> seating.Shown:
    """The seat in use in this record, with the settings as its default."""
    held = standing(record, role)
    if held is None or held.took is None:
        return seating.seat_of(role, checkout, home)
    return seating.parsed(
        held.took, role, f"the stand-in of {role}", seat_lines.STAND_IN
    )


class WithFallback(seating.Shown, frozen=True, kw_only=True, omit_defaults=False):
    """A seat in use, and the fallback that may open in its place when its agent gives an
    error; None when none may."""

    fallback: str | None


def brainstorm_seat(here: Here, slug: str) -> WithFallback:
    """The brainstorm's seat in the task, and its fallback: the settings' fallback when its
    agent may sit there and it is not the brainstorm's own seat."""
    seat = shown(here, slug, "brainstorm")
    fallback = seating.seat_of("fallback", here.where.checkout, here.home)
    return WithFallback(
        **msgspec.structs.asdict(seat),
        fallback=standing_in("brainstorm", seat.seat, fallback),
    )


class WorkerShown(seating.Shown, frozen=True, kw_only=True, omit_defaults=False):
    """A worker's seat in use, and the agent file Claude Code's Agent tool starts for it while
    the seat is Lem's default; None when a file of the settings or a stand-in names it, and
    `lem seat run` starts it."""

    definition: str | None


def worker_seat(here: Here, slug: str, role: seating.Role) -> WorkerShown:
    """The worker's seat in the task; at Lem's default, the model and the effort of the agent
    file the Agent tool starts, which decides them there."""
    seat = shown(here, slug, role)
    if seat.agent != "claude" or seat.source != DEFAULT:
        return WorkerShown(**msgspec.structs.asdict(seat), definition=None)
    path = builder_definition.definition(
        here.worktree(slug) or here.where.checkout, role
    )
    model, effort = builder_definition.named(path)
    return WorkerShown(
        agent=seat.agent,
        model=model,
        effort=effort,
        seat=line_of(seat.agent, model, effort),
        source=seat.source,
        definition=str(path),
    )


def line_of(agent: str, model: str | None, effort: str | None) -> str:
    """A seat's line, `agent/model:effort`, with each part it does not name left out."""
    named = f"/{model}" if model else ""
    return f"{agent}{named}:{effort}" if effort else f"{agent}{named}"


def failed(here: Here, slug: str, failure: StandIn) -> seat_lines.Decision:
    """Put a seat's error on the task's record: the fallback stands in, or the task is
    blocked; the decision, with its line for the owner."""
    seating.parsed(failure.failed, failure.seat, "--seat", "--seat")
    fallback = seating.seat_of("fallback", here.where.checkout, here.home)
    took = replace(failure, took=took_seat(failure, fallback))
    record = tasks.read(here.where.state, slug)
    tasks.update(
        here.where.state, slug, partial(with_failure, failure=took), record.revision
    )
    return seat_lines.Decision.of(slug, took)


def took_seat(failure: StandIn, fallback: seating.Shown) -> str | None:
    """The fallback's seat when it may stand in for the seat that failed, else None."""
    return standing_in(failure.seat, failure.failed, fallback)


def standing_in(
    role: seating.Role, failed_seat: str | Literal[False], fallback: seating.Shown
) -> str | None:
    """The fallback's seat when it may stand in for `role`'s seat `failed_seat`, else None: it
    is off, it is that seat, or its agent may not sit in the role."""
    agents = rule(role).agents
    if fallback.seat is False or fallback.seat == failed_seat:
        return None
    allowed = fallback.agent is not None and fallback.agent in agents
    return fallback.seat if allowed else None


def with_failure(record: Record, *, failure: StandIn) -> Record:
    """The record with the stand-in; with no fallback, the block, unless the task waits for
    the owner already, whose hold stays (the block is on its journal and its stand-ins, and
    his go on clears it). Refused for a task that ended: a late error blocks nothing."""
    task = record.task
    if task.status in ENDED:
        raise Refusal(
            "ended",
            f"{task.slug} is {task.status}: no seat of an ended task runs any more",
            "nothing: the error came after the task's end",
        )
    held = None if failure.took else "blocked"
    entry = StateNoted(
        at=failure.at, status=task.status, hold=held, line=seat_lines.said(failure)
    )
    if held and task.hold is None:
        task = replace(task, hold=seat_lines.blocked(task.slug, failure))
    if failure.seat in WORKER_SEATS:
        changed = replace(task, worker_stand_ins=(*task.worker_stand_ins, failure))
    else:
        changed = replace(task, stand_ins=(*task.stand_ins, failure))
    return replace(record, task=changed, journal=(*record.journal, entry))


def every_stand_in(task: Task) -> tuple[StandIn, ...]:
    """The stand-ins of the task's every seat: the reviewer's, the planner's and the merge
    agent's, then the workers'."""
    return (*task.stand_ins, *task.worker_stand_ins)
