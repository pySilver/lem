"""The told files one message of the scan's review in Lem's home folder carries
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 3; decision 7; decision 5 of the plan of
the whole, `docs/plans/2026-12-13-periodic-review-one-message.md`).

A message of the home review, a review or a withdrawal, carries the told file `scan/told/RUN.md` of
each ended run that filed a proposal, has no receipt and whose proposals all have a verdict or a
checkout that does not read (`ready_of`); the file is written only for that message
(`written`), and a run whose told file goes with no home message writes none until one goes. A run
with a proposal that still waits for its reviewer is held, with why (`held_of`), and its told file
goes with a later home message. A review also links, for each finding it asks, the told file of
the run that filed it, by the finding's label: one an earlier message carried, or one this message
carries; a finding whose run is held links none, as `review_carried.py` says of a repository's
review. The scan's message carries no count of builder decisions.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import review_carried
from lem.addons.scan import history, past, told
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.review_sent import Entry, Pair
    from lem.records.scan_runs import Run

# The verdicts that leave a proposal with none yet. A proposal whose checkout does not read
# (`unread`: its folder is gone, or its records do not read) waits for no reviewer, as the stage
# starts none for it: its run goes with why.
UNDECIDED = frozenset(("waiting",))


class HeldRun(Frozen, frozen=True, kw_only=True):
    """A run whose told file goes with no message yet, and why."""

    run: Moment
    why: str


def waits(folder: Path, run: Run) -> str | None:
    """Why the told file of `run` goes with no message yet: a proposal of it has no verdict,
    and its told file is not written; None when it may go."""
    waiting = [one.proposal for one in run.verdicts if one.verdict in UNDECIDED]
    if not waiting or told.path_of(folder, run).is_file():
        return None
    named = ", ".join(waiting)
    return f"no verdict yet on {named}"


def held_of(folder: Path, runs: tuple[Run, ...]) -> tuple[HeldRun, ...]:
    """Each run of `runs` whose told file goes with no message yet, with why."""
    whys = ((run.at, waits(folder, run)) for run in runs)
    return tuple(
        HeldRun(run=moment, why=why) for moment, why in whys if why is not None
    )


def ready_of(folder: Path, runs: tuple[Run, ...]) -> tuple[Run, ...]:
    """Each run of `runs` whose told file the next message of the home review carries."""
    return tuple(run for run in runs if waits(folder, run) is None)


def by_path(folder: Path) -> dict[str, Run]:
    """Each ended run of the scan's folder `folder`, by the path of its told file."""
    runs = past.ended_runs(history.kept(folder))
    return {str(told.path_of(folder, run)): run for _, run in runs}


def owners_of(folder: Path) -> dict[Pair, Run]:
    """The ended run that filed each proposal, by the pair of its checkout and its name."""
    return {
        (finding.checkout, finding.proposal): run
        for run in by_path(folder).values()
        for finding in run.findings
        if finding.checkout is not None and finding.proposal is not None
    }


def named_of(
    folder: Path,
    runs: tuple[Run, ...],
    entry: Entry,
) -> dict[str, Path]:
    """The told file of the run of each finding the review `entry` asks, by its label: one
    written already, or one of a run of `runs` that this message carries; none for a finding
    whose run is held."""
    ready = {run.at for run in ready_of(folder, runs)}
    owners = owners_of(folder)
    named: dict[str, Path] = {}
    for asking in entry.findings:
        path = linked(folder, owners.get(asking.pair), ready)
        if path is not None:
            named[asking.shown] = path
    return named


def linked(folder: Path, run: Run | None, ready: set[Moment]) -> Path | None:
    """The told file of `run` that a message links: one written already, or one of a run
    whose moment is in `ready`, which the message carries; None for no run, or a held one."""
    if run is None:
        return None
    path = told.path_of(folder, run)
    return path if path.is_file() or run.at in ready else None


def carried_of(
    folder: Path, runs: tuple[Run, ...], entry: Entry
) -> review_carried.Carried:
    """What the message of the entry `entry` carries: the told file of each run of `runs` that
    may go, and the told file of each finding it asks, each once, the older run first."""
    named = named_of(folder, runs, entry)
    ready = (told.path_of(folder, run) for run in ready_of(folder, runs))
    paths = tuple(sorted({*named.values(), *ready}))
    return review_carried.Carried(told=paths, named=named, counted=())


def written(folder: Path, runs: tuple[Run, ...]) -> None:
    """Write the told file of each run of `runs` that the message carries, when it is not
    there; never one written already."""
    for run in ready_of(folder, runs):
        told.written(folder, run)
