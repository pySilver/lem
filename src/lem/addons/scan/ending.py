"""`lem scan end`: the run's findings, checked against what `lem scan begin` printed, counted, and
filed as proposals where they come back.

The writes go in this order (the plan of 2026-12-08, question 1): the day's record in Lem's home
folder with the run and each filing it will make, then each checkout's proposals under the run's
moment, then the run marked ended. An `end` again of a run that did not end makes its filings
from the record; of one that ended, it is refused. Each checkout the run read whole gets the
run's moment as its next `since`, and one the run names as not read whole keeps its own.
"""

from typing import TYPE_CHECKING

from lem.addons.scan import checks, claims, counting, filing, history, saving
from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.records.scan_runs import Read, Run

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from lem.addons.scan.given import EndGiven
    from lem.records.scan_claim import Claim


class FiledIn(Frozen, frozen=True, kw_only=True):
    """The proposals the run filed in one checkout, by their names."""

    checkout: str
    names: tuple[str, ...]


class Ended(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What `end` did: the day's report and record, each checkout's proposals, and each finding
    it kept in the report, by its name."""

    report: str
    record: str
    filed: tuple[FiledIn, ...]
    kept: tuple[str, ...]


def reads_of(claim: Claim, given: EndGiven) -> tuple[Read, ...]:
    """What the run read of each checkout, whole unless the run names it."""
    unread = {one.checkout: one.why.strip() for one in given.unread}
    return tuple(
        Read(
            name=checkout.name,
            path=checkout.path,
            since=checkout.since,
            until=checkout.until,
            whole=checkout.path not in unread,
            why=unread.get(checkout.path),
        )
        for checkout in claim.checkouts
    )


def run_of(claim: Claim, given: EndGiven, first: int) -> Run:
    """The run as the day's record keeps it, its findings numbered from `first`."""
    findings = tuple(
        counting.counted(claim, finding, number)
        for number, finding in enumerate(given.findings, first)
    )
    return Run(
        at=claim.at,
        session=claim.session,
        took_over=claim.took_over,
        read=given.read.strip(),
        checkouts=reads_of(claim, given),
        not_read=claim.gone,
        findings=findings,
        ended=None,
        verdicts=(),
    )


def outcome_of(folder: Path, run: Run) -> Ended:
    """What the ended run filed and kept."""
    filed: dict[str, list[str]] = {}
    for one in run.findings:
        if one.proposal is not None and one.checkout is not None:
            filed.setdefault(one.checkout, []).append(one.proposal)
    day = run.at.date()
    return Ended(
        report=str(saving.report_of(folder, day)),
        record=str(history.path_of(folder, day)),
        filed=tuple(
            FiledIn(checkout=path, names=tuple(named)) for path, named in filed.items()
        ),
        kept=tuple(
            history.name_of(day, finding.number)
            for finding in run.findings
            if finding.proposal is None
        ),
    )


def started(folder: Path, claim: Claim, given: Callable[[], EndGiven]) -> Run:
    """The run of the claim as the day's record holds it, written there first when it is not;
    refused for a run that ended."""
    before = history.read(history.path_of(folder, claim.at.date()))
    runs = before.runs if before else ()
    run = {one.at: one for one in runs}.get(claim.at)
    if run is not None and run.ended is not None:
        raise Refusal(
            "scan-ended",
            "this run of the scan ended already",
            "run lem scan tell",
        )
    if run is not None:
        return run
    first = 1 + sum(len(one.findings) for one in runs)
    made = run_of(claim, checks.checked(claim, given()), first)
    saving.saved(folder, made)
    return made


def ended(
    home: Path, caller: str | None, given: Callable[[], EndGiven], now: datetime
) -> Ended:
    """End the run of the session `caller`: its record, its filings, its end."""
    folder = claims.folder_of(home)
    claim = claims.held_by(folder, caller)
    run = started(folder, claim, given)
    report = saving.report_of(folder, run.at.date())
    done = filing.finished(run, report, now)
    saving.saved(folder, done)
    return outcome_of(folder, done)
