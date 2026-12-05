"""A write of a task's record that checks what it changes against the record it writes: the
record is read, the change made from it, and the write refused as stale when another write came
first; then it is read and made again. So two writes at once each take a number of their own,
and each check runs on the record it changes (`decisions.Task.add` on `main`, under one lock).
A make that gives no change writes nothing: the record keeps its revision."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.record import Record

type Change = Callable[[Record], Record]
# What makes a write from the record as it is: the change, or None for no write, and what the
# command says of it.
type Make[Outcome] = Callable[[Record], tuple[Change | None, Outcome]]

# How many times a write is made again after another came first; each was one the record lock
# let through, so more means writers that never stop, not a slow one.
TRIES = 20
STALE = "stale"


def tried[Outcome](
    state: Path, slug: str, make: Make[Outcome]
) -> tuple[Record, Outcome] | None:
    """One try of the write: the saved record and the outcome made for its revision; with no
    change, the record as it was read and its outcome, with no write; None when another write
    came first."""
    record = tasks.read(state, slug)
    change, outcome = make(record)
    if change is None:
        return record, outcome
    try:
        saved = tasks.update(state, slug, change, record.revision)
    except Refusal as refusal:
        if refusal.code != STALE:
            raise
        return None
    return saved, outcome


def committed[Outcome](
    state: Path, slug: str, make: Make[Outcome]
) -> tuple[Record, Outcome]:
    """Apply the change and give the saved record and the outcome made for its revision; with
    no change, the record as it was read and its outcome, with no write."""
    for _ in range(TRIES):
        done = tried(state, slug, make)
        if done is not None:
            return done
    raise Refusal(
        STALE,
        f"{slug} was written {TRIES} times while this write waited",
        "run the command again",
    )


def written[Outcome](state: Path, slug: str, make: Make[Outcome]) -> Outcome:
    """Write the change and give the outcome made for its revision."""
    return committed(state, slug, make)[1]


def updated(state: Path, slug: str, change: Change) -> Record:
    """Apply a pure change under the record lock and give the saved record."""
    return committed(state, slug, lambda record: (change, None))[0]
