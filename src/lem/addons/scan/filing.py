"""The filings of a run of the scan: each finding that files becomes a proposal of the kind `scan`
in the checkout it names, one add of the proposals (`addons/proposals/adding.py`) for each
checkout, under the run's moment (the plan of 2026-12-08, question 1).

The day's record in Lem's home folder names each filing before any is made, so a run whose
session died between two adds is finished by the next `lem scan begin` the same way: an add whose
record holds a run of that moment already is not made again, and its names are read back from
that run. A proposal's `source` names each session by its task's folder in its checkout and its
transcript's path, so that the reviewer reads each record where it is (question 7).
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import adding, days, names
from lem.addons.proposals.given import Given, RunGiven
from lem.kernel import clock
from lem.store import places

if TYPE_CHECKING:
    from lem.addons.proposals.record import Kind
    from lem.records.base import Moment
    from lem.records.scan_reads import Spot
    from lem.records.scan_runs import Finding, Run

# Why a finding files nothing when its checkout's folder went away before the add.
GONE = "the checkout's folder was gone when the scan filed"
KIND: Kind = "scan"


def task_folder(spot: Spot) -> Path:
    """The folder of the task of the session `spot`, in its checkout."""
    return Path(spot.checkout) / places.STATE / "tasks" / spot.task


def source_of(finding: Finding, at: Moment) -> str:
    """The proposal's source: the run, then each session the code counted."""
    lines = (
        f"- {task_folder(spot)} (transcript {spot.transcript})"
        for spot in finding.sessions
    )
    head = (
        f"The scan of {clock.minute(at)} counted {finding.counted} sessions in "
        f"{finding.repositories} repositories:"
    )
    return "\n".join((head, *lines))


def given_of(finding: Finding, at: Moment) -> Given:
    """The proposal of the finding as a run gives it."""
    return Given(
        area=finding.area,
        move=finding.move,
        body=finding.body,
        source=source_of(finding, at),
        where=finding.where,
    )


def done_before(state: Path, run: Run) -> tuple[str, ...] | None:
    """The names of the proposals the checkout's record holds from `run` already, None when
    it holds no run of that moment."""
    day = run.at.date()
    before = days.read(days.path_of(state, KIND, day), KIND)
    runs = before.runs if before else ()
    done = {one.at: one for one in runs}.get(run.at)
    if done is None:
        return None
    return tuple(names.name_of(KIND, day, number) for number in done.proposals)


def filed_in(checkout: str, run: Run, report: Path) -> tuple[str, ...]:
    """File the run's findings for `checkout`, in their order, once; their proposals' names."""
    state = places.state_of(Path(checkout))
    done = done_before(state, run)
    if done is not None:
        return done
    mine = (finding for finding in run.findings if finding.checkout == checkout)
    told = RunGiven(
        read=(
            f"the scan of {clock.minute(run.at)} read the task sessions of each repository "
            f"Lem knows on this Mac since its last scan; its report is {report}"
        ),
        proposals=tuple(given_of(finding, run.at) for finding in mine),
    )
    return adding.added(state, KIND, run.at.date(), told, run.at).names


def with_names(run: Run, checkout: str, named: tuple[str, ...] | None) -> Run:
    """The run with the proposals' names of the findings of `checkout`, in their order; with
    why they file nothing when `named` is None."""
    queue = list(named or ())
    findings: list[Finding] = []
    for finding in run.findings:
        mine = finding.checkout == checkout
        if mine and named is None:
            findings.append(msgspec.structs.replace(finding, why=GONE))
        elif mine:
            findings.append(msgspec.structs.replace(finding, proposal=queue.pop(0)))
        else:
            findings.append(finding)
    return msgspec.structs.replace(run, findings=tuple(findings))


def finished(run: Run, report: Path, now: Moment) -> Run:
    """Make each filing of the run, then mark it ended at `now`."""
    checkouts = dict.fromkeys(
        finding.checkout for finding in run.findings if finding.checkout is not None
    )
    for checkout in checkouts:
        named = filed_in(checkout, run, report) if Path(checkout).is_dir() else None
        run = with_names(run, checkout, named)
    return msgspec.structs.replace(run, ended=now)
