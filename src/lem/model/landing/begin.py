"""The record a start writes: the round begun, the task `landing`, and for an open task's new
round its count and its journal entry, whose line names what started the round
(`begin_cause.py`), or the server's start line (`FRONT`) for a round whose start is the board's
server's by the rule of the front's run (`front_round.starts`), which opens the round that the
server's run takes; or the block of a task whose project names no command of the checks
(`land.start_locked` on `main`)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import (
    begin_cause,
    careful_words,
    front_round,
    front_stop,
    merge_recheck,
    start_said,
)
from lem.records.holds import Blocked
from lem.records.journal.merge import LandAgain
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.start import Started
    from lem.records.record import Record

CONFLICT = "the forge calls the pull request conflicting: the branch goes onto the base"
CAREFUL = "the owner called the request careful: the full review runs"
FIRST = "the checks start"
# The line of a round whose start is the server's: the start line of the front's run.
FRONT = front_stop.START


def again(landing: Landing, started: Started) -> Landing:
    """An open task's landing in a new round: counted, back in `preparing`, and with no
    resolution of a conflict of a round before."""
    refused = landing.refused
    if refused and refused.source == "lem" and refused.kind == "tip":
        refused = None
    return replace(
        landing,
        round=started.round,
        relands=landing.relands + 1,
        phase="preparing",
        started=started,
        resolution=None,
        refused=refused,
    )


def line_of(record: Record, started: Started, world: World) -> str:
    """The line of the task's move to `landing`: for an open task's new round, the server's
    start line when the start is the server's by the rule of the front's run, else what
    started it, read from the record and the world `world` the start gathered."""
    if started.conflicting:
        return CONFLICT
    if careful_words.after_proposal(record):
        return CAREFUL
    landing = record.landing or Landing()
    if landing.phase != "open":
        return FIRST
    if front_round.starts(record, front_round.of_world(world)):
        return FRONT
    return begin_cause.cause_of(record, landing, world)


def begun(record: Record, started: Started, world: World) -> Record:
    """The record with the round begun, the task `landing` and unblocked; a new round of an
    open task is counted and noted, with the cause it reads in `world`."""
    landing = record.landing or Landing()
    entries = (
        StateNoted(
            at=started.at, status="landing", line=line_of(record, started, world)
        ),
    )
    if landing.phase == "open":
        landing = again(landing, started)
        counted = LandAgain(
            at=started.at,
            round=started.round,
            relands=landing.relands,
            conflicting=started.conflicting,
        )
        entries = (counted, *entries)
    else:
        landing = replace(landing, started=started)
        if record.task.status == "ready" and merge_recheck.repair(landing):
            # A separate task repaired the base. Approval still needs proof of carry.
            landing = replace(landing, refused=None)
    task = replace(record.task, status="landing", since=started.at, hold=None)
    journal = (*record.journal, *entries)
    return replace(record, task=task, landing=landing, journal=journal)


def blocked(record: Record, refusal: Refusal, now: Moment) -> Record:
    """The record of a task that `start` blocked for want of a command of the checks; a task
    blocked so already is left as it is."""
    if is_blocked(record):
        return record
    made = Blocked(why=start_said.NO_CHECKS, fix=refusal.fix, since=now)
    entry = StateNoted(
        at=now, status=record.task.status, hold="blocked", line=refusal.why
    )
    task = replace(record.task, hold=made)
    return replace(record, task=task, journal=(*record.journal, entry))


def is_blocked(record: Record) -> bool:
    """Whether `start` blocked the task already for want of a command of the checks."""
    hold = record.task.hold
    return isinstance(hold, Blocked) and hold.why == start_said.NO_CHECKS
