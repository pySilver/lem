"""The jobs of a task that run outside its session's turn, from its record alone: a builder of the
task at work, and a merge agent started on the proposed tip that has not answered.

The board server's merge duty asks both before it wakes an open task's session
(`board/duties/merge_wakes.py`), and `lem land next SLUG --record` names the one at work as the
task's `job` (`app/landing/next_record.py`), so that a wake that reaches the session after its
step started costs one read. One rule, read by both.
"""

from typing import TYPE_CHECKING

from lem.model.landing import dispatches, green_proof, mergeread

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeDispatch
    from lem.records.record import Record
    from lem.records.work import Span

# The span of a builder of the task, which is a job of the task while it is open.
BUILDER = "builder"


def building(record: Record) -> Span | None:
    """The open builder span of the task, the newest: a builder of the task is at work; None
    when none is open."""
    named = [span for span in record.task.spans if span.name == BUILDER]
    found = [span for span in named if span.end is None]
    return found[-1] if found else None


def dispatched(record: Record, base: str) -> MergeDispatch | None:
    """Wait only for a reply the task can still accept. An older dispatch lacks a
    digest of the criteria, so the session must issue a fresh brief."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if landing is None or proposed is None:
        return None
    start = dispatches.current(landing, proposed.tip, base)
    if not start or start.criteria_digest != green_proof.criteria_digest(record.task):
        return None
    answers = (read for read in landing.reads if read.dispatch == start.number)
    return None if any(mergeread.settled(read) for read in answers) else start
