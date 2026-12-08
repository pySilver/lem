"""What a new run of the scan takes from the kept day's records (`history.py`).

A checkout's `since` is the `until` of the newest ended run that read it whole, so a checkout a
run named as not read whole is read again from where it stood. A held finding is one of an ended
run that no proposal holds: it was not filed, it named no filed cause, and no finding that filed
or that named a filed cause named it as the same cause. A run that did not end is one whose
filings a takeover finishes.
"""

from typing import TYPE_CHECKING

from lem.addons.scan.history import name_of
from lem.records.scan_reads import Held

if TYPE_CHECKING:
    import datetime as dt

    from lem.addons.scan.history import Kept
    from lem.records.base import Moment
    from lem.records.scan_runs import Finding, Run

type Dated = tuple[tuple[dt.date, Run], ...]


def ended_runs(records: Kept) -> Dated:
    """Each run that ended, with its day, oldest first."""
    every = ((record.date, run) for record in records for run in record.runs)
    return tuple(pair for pair in every if pair[1].ended is not None)


def since_of(records: Kept, checkout: str) -> Moment | None:
    """Where the next read of `checkout` starts: the `until` of the newest ended run that read
    it whole, None when none did."""
    parts = (part for _, run in ended_runs(records) for part in run.checkouts)
    ends = (part.until for part in parts if part.path == checkout and part.whole)
    return max(ends, default=None)


def used_of(runs: Dated) -> set[str]:
    """The held findings that a finding which filed, or which named a filed cause, named as
    the same cause."""
    findings = (finding for _, run in runs for finding in run.findings)
    return {name for finding in findings if unheld(finding) for name in finding.same_as}


def unheld(finding: Finding) -> bool:
    """Whether a proposal holds the finding, or it named a filed cause."""
    return finding.proposal is not None or finding.named is not None


def held_of(records: Kept) -> tuple[Held, ...]:
    """The findings of the ended runs that no proposal holds, by their names."""
    runs = ended_runs(records)
    used = used_of(runs)
    return tuple(one for one in named_of(runs) if one.name not in used)


def named_of(runs: Dated) -> tuple[Held, ...]:
    """Each finding of `runs` that no proposal holds and that names no filed cause."""
    every = ((day, finding) for day, run in runs for finding in run.findings)
    return tuple(
        Held(
            name=name_of(day, finding.number),
            cause=finding.cause,
            sessions=finding.sessions,
        )
        for day, finding in every
        if not unheld(finding)
    )


def unended(records: Kept) -> tuple[Run, ...]:
    """The runs that did not end: their filings wait for a takeover."""
    return tuple(run for record in records for run in record.runs if run.ended is None)
