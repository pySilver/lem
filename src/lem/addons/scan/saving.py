"""A day's record of the scan written with its report: `scan/DAY.json` first, then `scan/DAY.md`
made from it, so that the report never says more than the record holds."""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.scan import history, report
from lem.kernel import files
from lem.records.scan_runs import ScanDay

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.records.scan_runs import Run


def report_of(folder: Path, day: dt.date) -> Path:
    """The report of `day` in the scan's folder."""
    return history.path_of(folder, day).with_suffix(".md")


def with_run(record: ScanDay, run: Run) -> ScanDay:
    """The record with `run` in the place of the run of its moment, or after the others."""
    moments = [one.at for one in record.runs]
    if run.at not in moments:
        return msgspec.structs.replace(record, runs=(*record.runs, run))
    runs = list(record.runs)
    runs[moments.index(run.at)] = run
    return msgspec.structs.replace(record, runs=tuple(runs))


def saved(folder: Path, run: Run) -> ScanDay:
    """Write the run into the record of its day, then the day's report; the record."""
    day = run.at.date()
    path = history.path_of(folder, day)
    before = history.read(path) or ScanDay(date=day, runs=())
    record = with_run(before, run)
    history.write(path, record)
    text = report.text_of(record)
    files.write_whole(report_of(folder, day), text.encode())
    return record
