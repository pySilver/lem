"""What the code decides of each finding of a run: the sessions it counts, and whether it files,
in which checkout, or why it stays in the report (the plan of 2026-12-08, "The code, not the
agent, applies the limit").

A finding counts each distinct pair of a checkout and a transcript of its own sessions and of
each held finding it names. It files only when it comes back, in two tasks or in two
repositories: the owner's limit as he passed it on 2026-12-07 ("It files a finding only when the
finding recurs, in two or more sessions or in two or more repositories"), whose numbers are a
first guess, counted by task (the plan of 2026-12-08, criterion 2): a task has several
sessions and an update of Lem restarts one, so two sessions of one task are one incident. A
finding that names a filed cause stays in the report or files with a new fact (`causes.py`).
"""

from typing import TYPE_CHECKING

from lem.addons.scan import causes, lem_copy
from lem.addons.scan.given import LEM
from lem.records.base import Frozen
from lem.records.scan_reads import Spot
from lem.records.scan_runs import Finding

if TYPE_CHECKING:
    from lem.addons.scan.given import FindingGiven
    from lem.records.scan_claim import Claim

# A finding files when the code counts this many tasks, or this many repositories.
TASKS = 2
REPOSITORIES = 2
ONCE = "seen in one task of one repository"


class Outcome(Frozen, frozen=True, kw_only=True):
    """Where a finding files, or why it stays in the report, and its issue link."""

    checkout: str | None = None
    why: str | None = None
    link: str | None = None


def spots_of(claim: Claim, finding: FindingGiven) -> tuple[Spot, ...]:
    """The sessions the code counts for `finding`: its own, then those of each held finding
    it names, each pair of a checkout and a transcript once."""
    tasks = {
        (checkout.path, transcript.path): transcript.task
        for checkout in claim.checkouts
        for transcript in checkout.transcripts
    }
    own = (
        Spot(
            checkout=one.checkout,
            transcript=one.transcript,
            task=tasks[one.checkout, one.transcript],
        )
        for one in finding.sessions
    )
    held = (one for one in claim.held if one.name in finding.same_as)
    return once_each((*own, *(spot for one in held for spot in one.sessions)))


def once_each(spots: tuple[Spot, ...]) -> tuple[Spot, ...]:
    """`spots` in their order, each pair of a checkout and a transcript at its first place."""
    unique: dict[tuple[str, str], Spot] = {}
    for spot in spots:
        unique.setdefault((spot.checkout, spot.transcript), spot)
    return tuple(unique.values())


def destination(claim: Claim, finding: FindingGiven, text: str) -> Outcome:
    """The checkout a finding that comes back files in, or why it stays in the report."""
    if finding.owner != LEM:
        return Outcome(checkout=finding.owner)
    found = lem_copy.copies(claim)
    if len(found) == 1:
        return Outcome(checkout=found[0])
    link = lem_copy.issue_link(finding.move.strip(), text)
    return Outcome(why=lem_copy.why_kept(found), link=link)


def comes_back(spots: tuple[Spot, ...]) -> bool:
    """Whether the sessions `spots` make a finding that comes back: in two tasks, each a task
    of its checkout, or in two repositories."""
    found = {(spot.checkout, spot.task) for spot in spots}
    repositories = {spot.checkout for spot in spots}
    return len(found) >= TASKS or len(repositories) >= REPOSITORIES


def decided(
    claim: Claim,
    finding: FindingGiven,
    spots: tuple[Spot, ...],
    *,
    kept: str | None,
    body: str,
) -> Outcome:
    """Where the finding files, or why it stays: `kept`, why the cause it names keeps it in
    the report, or since it does not come back."""
    if kept is not None:
        return Outcome(why=kept)
    if not comes_back(spots):
        return Outcome(why=ONCE)
    where = finding.where.strip()
    text = f"{body}\n\nWhere it would change: {where}"
    return destination(claim, finding, text)


def counted(claim: Claim, finding: FindingGiven, number: int) -> Finding:
    """The finding as the day's record keeps it, with what the code decided."""
    spots = spots_of(claim, finding)
    named = causes.named_of(claim, finding)
    outcome = decided(claim, finding, spots, kept=named.kept, body=named.body)
    return Finding(
        number=number,
        cause=finding.cause.strip(),
        area=finding.area,
        move=finding.move.strip(),
        body=named.body,
        where=finding.where.strip(),
        owner=finding.owner,
        sessions=spots,
        same_as=finding.same_as,
        named=None if named.cause is None else named.cause.name,
        cause_kept=named.kept is not None,
        counted=len(spots),
        repositories=len({spot.checkout for spot in spots}),
        checkout=outcome.checkout,
        proposal=None,
        why=outcome.why,
        link=outcome.link,
        refuted=named.refuted,
    )
