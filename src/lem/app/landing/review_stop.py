"""`lem land stop SLUG`: put back the hold of the stop after review rounds that keep leaving a
must-fix, under the task's step lock (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`,
task 2).

`lem land next` names it while the rule stops the task and its hold is not on the task: a move
cleared it, or the release before recorded the round that makes the stop, so that no write of
this release put the hold. It puts the hold back, in place of the owner's wait for his read of
the plan too, whose build waits for his answer to the stop, and does nothing else: the list of
reasons the pull request is not green at the stop stays as the round's write made it, and a round
whose write made none gets none (`model/landing/stop_list.py`); with the hold
of the stop's round already on the task it changes nothing; and it refuses when the rule does not
stop the task, or when another hold comes first (`model/landing/review_stop.refused`). The
hold's one place is the board's server's message in the owner's Inbox, so the command's `say` is
the one line the session shows, as `checks_repair.py`'s: the stop in plain words, the board's
address of the task's thread (`link`, which the command line reads), and that he may type his
answer in the session.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import say
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.model.landing import phases, review_stop
from lem.model.owner import inbox_line
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record

# The step's name on the task's step lock, which names its command.
STEP = "land stop"


def line(slug: str, why: str, link: str | None) -> str:
    """The one line of the stop's wait, whose hold says `why`, with the board's address
    `link` of its thread."""
    return inbox_line.line(
        f"The landing of {slug} waits for the owner: {why}", slug, link
    )


def said(folder: Path, slug: str, at: Moment, link: str | None) -> str | None:
    """The stop's one line when the write at `at` put the stop's hold on the task `slug`;
    None otherwise (`lem land read --record`)."""
    task = tasks.read(places.workspace(folder).state, slug).task
    hold = review_stop.waiting(task)
    if hold is None or hold.since != at:
        return None
    return line(slug, hold.why, link)


def unlanded(record: Record) -> bool:
    """Whether a move took the task out of its landing while the rule stops it, so that the
    stop's own commands, `lem land stop` and `lem land answer`, take it past
    `phases.settled`, which names the stop: its hold goes back and the owner's answer lifts
    it."""
    status = record.task.status
    if status in phases.LANDS or status in phases.ENDS:
        return False
    return review_stop.stopped(record, out=True) is not None


def put(record: Record, now: Moment) -> Record:
    """The record with the stop's hold back; the refusal when the landing names another
    step from the record alone, the rule does not stop the task, or another hold comes
    first."""
    early = None if unlanded(record) else phases.settled(record)
    if early is not None:
        raise say.not_due(record.task.slug, "stop", early)
    refusal = review_stop.refused(record)
    if refusal is not None:
        raise refusal
    return review_stop.blocked(record, now)


def run(folder: Path, slug: str, link: str | None = None) -> Envelope:
    """Put the stop's hold back on the task `slug`, with the board's address `link` of the
    task's thread in the line."""
    state = places.workspace(folder).state
    tasks.read(state, slug)
    now = clock.now()
    with steps.step(state, slug, STEP, now):
        record = release.checked(state, slug)
        updated = put(record, now)
        if updated is not record:
            updated = tasks.update(state, slug, lambda _: updated, record.revision)
    hold = review_stop.waiting(updated.task)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(updated.task)),
        say=None if hold is None else line(slug, hold.why, link),
    )
