"""The store's part of one run of retention over a state folder, which `lem prune` and the board
server take through `app/retention/run.py`. Keep each old ended task to its small record
(`old.py`), then remove old expert, panel, nap and cast folders (`folders.py`). Panels of tasks
that have not ended stay (`live.py`). A dry run says what would go, with no file changed. A task
whose journal is its summary already is folded no more, and its files are removed again only
when some are left, so a second run changes nothing.

The run is in parts that its caller may put a step between: `started` refuses a linked state
folder and gives the run's removals and its first answer, `found_of` reads each task's record
once and calls it, `folded_of` keeps the old tasks of that one read, and `finished` removes the
old folders and gives the answer with what was skipped and failed. `pruned` takes the four in a
row; the cut of a young ended task to its permitted files (`app/retention/`) goes between
`folded_of` and `finished`, on the records of the same read.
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


def pruned(state: Path, keep: int, source: str, now: datetime, *, dry: bool) -> Pruned:
    """Run retention over `state` with `keep` days, the number's source named, at `now`."""
    removal, begun = started(state, keep, source, now, dry=dry)
    found = found_of(removal, begun.before)
    return finished(removal, folded_of(removal, begun, found, now))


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


def folded_of(
    removal: files.Removal, begun: Pruned, found: Found, now: datetime
) -> Pruned:
    """Keep each old task of `found` to its small record, and count the tasks by what
    retention does with each."""
    return kept_of(removal, counted(begun, found.calls), aged_of(found), now)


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


def kept_of(
    removal: files.Removal, counts: Pruned, aged: list[Record], now: datetime
) -> Pruned:
    """Fold each old task's journal and remove its files, and the totals of both."""
    kept_by_task = [old.keep(removal, one, counts.before, now) for one in aged]
    summarized = tuple(one for one, _ in kept_by_task if one is not None)
    kept = tuple(one for _, one in kept_by_task if one is not None)
    return msgspec.structs.replace(
        counts,
        tasks=kept,
        summarized=summarized,
        entries=sum(one.entries for one in summarized),
        files=sum(len(one.files) for one in kept),
        bytes=sum(one.bytes for one in kept),
    )
