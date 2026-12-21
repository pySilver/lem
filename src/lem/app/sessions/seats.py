"""The seat a task's role takes, the fallback that stands in when its agent gives an error, and
the owner's go on (`project.cmd_seat`, `cmd_seat_failed` and `cmd_seat_again` on `main`). Every
stage that opens a seat's agent takes it from `lem seat show`: the fallback while it stands in
for the task, else the seat the settings name. When a stage sees an error of a seat's agent
(`seat_lines.ERRORS`), `lem seat failed` decides whether the configured fallback may stand in.
The stand-in holds the seat until the task ends or the owner's go on, and the pull request says
so. With no permitted stand-in the task is blocked with the seat named. With `--stand-in ROLE`
the owner's retry ends just that role's stand-in, even without a block, so the next start reads
the settings again. The brainstorm has no stand-in record: `lem seat show SLUG brainstorm`
gives its seat with the fallback that may open it in its place by the same rule, or none, each
on Claude Code or Codex, and the stage that opens it logs which seat ran as a decision of
Lem's.
"""

from functools import partial
from typing import TYPE_CHECKING, Literal

import msgspec
from msgspec.structs import replace

from lem.adapters import builder_definition, codex_launch
from lem.app.sessions import seat_lines, seating, worker_start
from lem.kernel.errors import Refusal
from lem.records.journal.task import StateNoted
from lem.records.work import WORKER_SEATS, FirstStandIn
from lem.settings.places import DEFAULT
from lem.settings.seats import joined, rule
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.records.work import StandIn

# The statuses of a task that ended: no seat of it runs any more.
ENDED = frozenset(("landed", "answered", "dropped"))
# The brief of the brainstorm's companion, in the task's folder (`stages/brainstorm.md`, step 2).
BRAINSTORM_BRIEF = "brainstorm-brief.md"


def standing(record: Record, role: str) -> StandIn | None:
    """The stand-in that holds `role` for the task: its newest with no go on since."""
    held = [one for one in record.task.every_stand_in if one.seat == role]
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
    error, None when none may; with the line a Codex companion runs for each, None for one on
    Claude Code, whose line the harness gives."""

    fallback: str | None
    command: str | None
    fallback_command: str | None


def brainstorm_seat(here: Here, slug: str) -> WithFallback:
    """The brainstorm's seat in the task, and its fallback: the settings' fallback when its
    agent may sit there and it is not the brainstorm's own seat; each on Codex with its line."""
    seat = shown(here, slug, "brainstorm")
    fallback = seating.seat_of("fallback", here.where.checkout, here.home)
    took = standing_in("brainstorm", seat.seat, fallback)
    brief = here.folder(slug) / BRAINSTORM_BRIEF
    return WithFallback(
        **msgspec.structs.asdict(seat),
        fallback=took,
        command=codex_line(seat, brief),
        fallback_command=None if took is None else codex_line(fallback, brief),
    )


def codex_line(seat: seating.Shown, brief: Path) -> str | None:
    """Lem's one interactive Codex line on `seat`, whose first prompt reads `brief`; None for
    a seat of another agent."""
    if seat.agent != codex_launch.AGENT:
        return None
    return codex_launch.line(seat.selected(), brief)


class WorkerShown(seating.Shown, frozen=True, kw_only=True, omit_defaults=False):
    """A worker's seat in use, the agent file whose rules it takes while the seat is Lem's
    default (None when a file of the settings or a stand-in names it), and where its model and
    its effort come from."""

    definition: str | None
    origin: worker_start.Origin


def worker_seat(here: Here, slug: str, role: seating.Role) -> WorkerShown:
    """The worker's seat in the task. At Lem's default, a Codex lead's is the seat `lem seat
    run` starts, and a Claude Code lead's the model and the effort of the agent file its Agent
    tool starts, which chooses an effort the file leaves out."""
    seat = shown(here, slug, role)
    if seat.agent != "claude" or seat.source != DEFAULT:
        return WorkerShown(
            **msgspec.structs.asdict(seat),
            definition=None,
            origin=worker_start.placed(seat),
        )
    tree = here.worktree(slug) or here.where.checkout
    lead = worker_start.lead_agent(here.folder(slug))
    took, origin = worker_start.on_default(seat, role, tree, lead)
    return WorkerShown(
        agent=took.agent,
        model=took.model,
        effort=took.effort,
        seat=joined(took.agent, took.model, took.effort),
        source=seat.source,
        definition=str(builder_definition.definition(tree, role)),
        origin=origin,
    )


def failed(
    here: Here, slug: str, failure: StandIn, *, only_fallback: str | None = None
) -> seat_lines.Decision:
    """Put a seat's error on the task's record: the fallback stands in, or the task is
    blocked; the decision, with its line for the owner."""
    seating.parsed(failure.failed, failure.seat, "--seat", "--seat")
    fallback = seating.seat_of("fallback", here.where.checkout, here.home)
    took = replace(failure, took=took_seat(failure, fallback, only_fallback))
    record = tasks.read(here.where.state, slug)
    tasks.update(
        here.where.state, slug, partial(with_failure, failure=took), record.revision
    )
    return seat_lines.Decision.of(slug, took)


def took_seat(
    failure: StandIn, fallback: seating.Shown, only_fallback: str | None = None
) -> str | None:
    """Under a limit, only the fallback the stage checked may stand in. The settings
    can change between that check and the call that records the failure."""
    if only_fallback == "none":
        return None
    if only_fallback is not None:
        seating.parsed(only_fallback, "fallback", "--only-fallback", "--only-fallback")
        if fallback.seat != only_fallback:
            return None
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
        first = msgspec.convert(failure, FirstStandIn, from_attributes=True)
        changed = replace(task, stand_ins=(*task.stand_ins, first))
    return replace(record, task=changed, journal=(*record.journal, entry))
