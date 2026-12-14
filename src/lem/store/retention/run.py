"""The store's parts of one run of retention over a state folder, which `lem prune` and the board
server take through `app/retention/run.py`: `started` refuses a linked state folder and gives the
run's removals and its first answer, `found_of` reads each task's record once and calls it
(`open`, `young` or `old`), `counted` counts the tasks by their call, and `finished` removes the
old expert, panel, nap and cast folders (`folders.py`) and gives the answer with what was skipped
and failed. Panels of tasks that have not ended stay (`live.py`). The app's run puts the whole
wipe of the old tasks (`wipe.py`) and the cut of the young ended ones between `counted` and
`finished`, on the records of the same read. A dry run says what would go, with no file changed.
"""

from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec

from lem.store import guard
from lem.store.retention import activity, files, old
from lem.store.retention.answer import Pruned
from lem.store.retention.folders import old_folders

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.retention.rules import Call


@dataclass(frozen=True, kw_only=True, slots=True)
class Found:
    """Every task record of the run that reads, each with what retention does with it."""

    records: tuple[Record, ...]
    calls: tuple[Call, ...]


def started(
    state: Path, keep: int, source: str, now: datetime, *, dry: bool
) -> tuple[files.Removal, Pruned]:
    """The removals of a run over `state` and its answer before any of them; a linked or
    unreadable state folder is refused."""
    files.refused_link(state)
    guard.readable(state)
    removal = files.Removal(top=state.resolve(), dry=dry)
    cutoff = now - timedelta(days=keep)
    begun = Pruned(
        dry_run=dry, keep_days=keep, source=source, before=cutoff, state=str(state)
    )
    return removal, begun


def found_of(removal: files.Removal, cutoff: datetime) -> Found:
    """Every task record of the state folder that reads, each called by `cutoff` with its
    session activity: the one read of the run."""
    records = old.records_of(removal)
    calls = [activity.call_of(removal.top, record, cutoff) for record in records]
    return Found(records=tuple(records), calls=tuple(calls))


def finished(removal: files.Removal, counted_run: Pruned) -> Pruned:
    """Remove the old folders, and the run's answer with them, its bytes, and what was skipped
    and failed."""
    folders = old_folders(removal, counted_run.before)
    return msgspec.structs.replace(
        counted_run,
        folders=folders,
        bytes=counted_run.bytes + sum(one.bytes for one in folders),
        skipped=tuple(removal.skipped),
        failed=tuple(removal.failed),
    )


def aged_of(found: Found) -> list[Record]:
    """The old tasks among `found`."""
    pairs = zip(found.records, found.calls, strict=True)
    return [record for record, call in pairs if call == "old"]


def counted(begun: Pruned, calls: tuple[Call, ...]) -> Pruned:
    """The run with how many tasks were open, young and old."""
    opened = calls.count("open")
    young = calls.count("young")
    aged = calls.count("old")
    return msgspec.structs.replace(begun, open=opened, young=young, old=aged)
