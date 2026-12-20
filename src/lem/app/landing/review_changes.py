"""The pure changes `read` writes through `store.tasks.update` (`land.cmd_read` on `main`): the
review's span starts with its brief or, for a copy of an early read, in the write of the round.
A start-over ends an interrupted review at the move to ready (`app/tasks/move.py`).
Otherwise its record ends the span, adds the attempt with its round
in the journal, marks a resolution read, notes once that a review called careful a request
whose plan did not, and puts the hold of the stop after review rounds that keep leaving a
must-fix in the same write as the round that makes it (`model/landing/review_stop.py`), with
the list of every reason the pull request is not green at that stop
(`model/landing/stop_list.py`).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import changes, review_archive
from lem.model.landing import green_proof, review_due, review_stop, stop_list
from lem.records.journal.landing import CarefulMissed, CheckEnd, ReviewRound
from lem.records.journal.task import SpanMark, StateNoted
from lem.records.landing.record import Landing
from lem.records.work import Span

if TYPE_CHECKING:
    from lem.model.landing.careful import Edits
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

SPAN = "review"


def job_of(attempt: int) -> str:
    """The job of a review's span: its attempt."""
    return f"attempt {attempt}"


def restarted(entry: object) -> bool:
    """The move that resets attempt numbers but keeps the passed checks."""
    return (
        isinstance(entry, StateNoted)
        and entry.status == "ready"
        and review_archive.boundary(entry)
    )


def limited(record: Record, *, now: Moment) -> Record:
    """The record with the session's word that the task limits the review, kept once: each
    later read of the task gives a valid early review to a reviewer (`review.limits`)."""
    if (record.landing or Landing()).review_limited is not None:
        return record
    return changes.landing(record, review_limited=now)


def current_run(record: Record, run: str) -> bool:
    """A start-over after this run retires its early read. Journal order breaks time ties."""
    for entry in reversed(record.journal):
        if restarted(entry):
            return False
        if isinstance(entry, CheckEnd) and entry.run == run:
            return True
    return True


def assigned(record: Record, attempt: int) -> bool:
    """Only a brief starts the span before the round is on record."""
    job = job_of(attempt)
    for entry in reversed(record.journal):
        if restarted(entry):
            return False
        if not isinstance(entry, SpanMark):
            continue
        if (entry.name, entry.job) == (SPAN, job):
            return True
    return False


def briefed(record: Record, *, repeated: bool) -> Record:
    """Two briefs of one attempt accept the same reply. If their criteria
    differ, neither brief can clear the merge."""
    draft = (record.landing or Landing()).draft
    if draft is None:
        return record
    digest = green_proof.criteria_digest(record.task)
    if repeated and draft.criteria_digest != digest:
        digest = None
    draft = replace(draft, criteria_digest=digest, review=None, evidence=None)
    return changes.landing(record, draft=draft)


def started(record: Record, *, attempt: int, now: Moment) -> Record:
    """The record with the review's span started, once for its attempt."""
    if assigned(record, attempt):
        return briefed(record, repeated=True)
    record = briefed(record, repeated=False)
    job = job_of(attempt)
    span = Span(name=SPAN, job=job, start=now)
    task = replace(record.task, spans=(*record.task.spans, span))
    mark = SpanMark(at=now, name=SPAN, edge="start", job=job)
    return changes.noted(replace(record, task=task), mark)


def closed(span: Span, job: str, now: Moment) -> Span:
    """The span ended at `now` when it is the open span of the review's `job`."""
    if (span.name, span.job, span.end) != (SPAN, job, None):
        return span
    return replace(span, end=now)


def ended(record: Record, *, attempt: int, now: Moment) -> Record:
    """The record with the review's open span of its attempt ended."""
    job = job_of(attempt)
    spans = tuple(closed(span, job, now) for span in record.task.spans)
    task = replace(record.task, spans=spans)
    mark = SpanMark(at=now, name=SPAN, edge="end", job=job)
    return changes.noted(replace(record, task=task), mark)


def missed(record: Record, review: Reviewed) -> Record:
    """The record with one note, the first time, that the review called careful a request
    whose plan did not: a lesson for the retro about the plan's call."""
    plan = record.task.plan
    called = plan is not None and bool(plan.careful)
    noted = any(isinstance(entry, CarefulMissed) for entry in record.journal)
    if not (review.answered and review.careful) or called or noted:
        return record
    rounds = len(review_due.rounds(record.landing or Landing()))
    entry = CarefulMissed(at=review.at, round=rounds, why=review.careful_why or "")
    return changes.noted(record, entry)


@dataclass(frozen=True, kw_only=True)
class Source:
    """An early answer starts its own span. Only a draft review can carry evidence."""

    automatic: bool = False
    verified: str | None = None


DIRECT = Source()


def recorded(
    record: Record,
    *,
    review: Reviewed,
    world: World,
    edits: Edits,
    source: Source = DIRECT,
) -> Record:
    """The record with the review attempt and everything it says, and the stop's hold when
    the attempt makes the stop, with the list of reasons the pull request is not green then,
    which the look `world` and the change's edits of Lem's settings `edits` give."""
    if source.automatic:
        record = started(record, attempt=review.attempt, now=review.at)
    landing = record.landing or Landing()
    resolution = landing.resolution
    if (
        resolution
        and review.of == "resolution"
        and review.later_run is None
        and review.answered
    ):
        resolution = replace(resolution, read=review.attempt)
    draft = landing.draft
    if draft and draft.tip == review.tip:
        draft = replace(draft, review=review.review, evidence=source.verified)
    added = changes.landing(
        record, reviews=(*landing.reviews, review), resolution=resolution, draft=draft
    )
    added = changes.noted(added, ReviewRound(at=review.at, review=review))
    added = ended(added, attempt=review.attempt, now=review.at)
    added = stop_list.kept(missed(added, review), world, edits)
    return review_stop.blocked(added, review.at)
