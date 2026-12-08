"""The read of a task's record before a step of its landing: a new merge call is checked
against the task's hold and the owner's late careful word first."""

from typing import TYPE_CHECKING

from lem.app.tasks import release
from lem.model.landing.merge_evidence import new_call_refusal

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import Verb
    from lem.records.record import Record


def has_intent(record: Record) -> bool:
    """Whether a merge call remains to reconcile."""
    return record.landing is not None and record.landing.intent is not None


def at_step(state: Path, slug: str, verb: Verb | None) -> Record:
    """Read before a step's effects; a merge with no call to reconcile is refused as a new
    call would be."""
    record = release.checked(state, slug)
    if verb == "merge" and not has_intent(record):
        stopped = new_call_refusal(record)
        if stopped is not None:
            raise stopped
    return record


def observed(state: Path, slug: str) -> Record:
    """Read for `next` and for a run's look, which change nothing."""
    return release.checked(state, slug)
