"""Jev's read of whether a finding is the same defect as each item of the backlog at the tip, and
each item another open task's branch adds (keyed `SLUG:PATH`, `model/landing/elsewhere.py`)
(`land.ask_alike` and `land.check_alike` on `main`), through the `Judge` port.

Every item is asked, each that no earlier run asked about, as the tip's commit has it (its
title, `where` and first line), never as a builder's edit in the worktree has it
(`land.cmd_alike` reads HEAD on `main`). With `jev.findings = false` in the team's settings
nothing is sent.
"""

from typing import TYPE_CHECKING

from lem.app.landing import jev_reads
from lem.model.landing import alike, alike_texts
from lem.model.landing.items import Defect
from lem.ports import judge as port
from lem.settings.load import team_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.filing_place import Shelf
    from lem.model.landing.items import BacklogItem
    from lem.records.landing.review import Finding, JevRead
    from lem.records.record import Record

type Shelved = tuple[BacklogItem, ...]
type Said = tuple[port.Score, ...]


def asked(
    judge: port.Judge, defect: Defect, shelved: Shelved, known: jev_reads.Scores
) -> jev_reads.Scores | port.NotAsked:
    """The score of each item for the defect: those `known` kept, and Jev's for the rest;
    None for an item Jev gave no score."""
    fresh = tuple(one for one in shelved if one.path not in known)
    if not fresh:
        return known
    told = port.Defect(where=defect.where, title=defect.title, what=defect.what)
    said = judge.same_items(told, tuple(map(candidate_of, fresh)))
    if isinstance(said, port.NotAsked):
        return said
    return {**known, **scores_of(said, fresh)}


def candidate_of(one: BacklogItem) -> port.Candidate:
    """An item of the backlog as Jev reads it: as the tip's commit holds it."""
    return port.Candidate(
        path=one.path, title=one.title, where=one.where, first=one.first
    )


def scores_of(said: Said, fresh: Shelved) -> jev_reads.Scores:
    """Jev's score of each item asked, by its path in the repository, or by `SLUG:PATH` for
    an item another open task's branch adds; None for an item it gave no score."""
    found: jev_reads.Scores = dict.fromkeys(one.path for one in fresh)
    scored = {one.path: one.score for one in said if one.path in found}
    return {**found, **scored}


def scored(scores: jev_reads.Scores) -> dict[str, float]:
    """The items Jev gave a score."""
    return {path: score for path, score in scores.items() if score is not None}


def found_for(
    context: Context, finding: Finding, shelf: Shelf, reads: list[JevRead]
) -> str:
    """The line of `file`'s refusal for one defect whose items Jev names, empty when it names
    none; the scores are kept either way."""
    defect = Defect(where=finding.where, title=finding.title, what=finding.what)
    key = alike.key_of(defect)
    known = jev_reads.scores(reads, key)
    said = asked(context.ports.judge, defect, shelf.every(), known)
    if isinstance(said, port.NotAsked):
        return ""
    reads.extend(jev_reads.comparisons(key, said, known, context.world.now))
    found = alike_texts.attached(
        alike.named(scored(said), shelf.every()), shelf.elsewhere
    )
    return alike.line_of(finding.id, finding.title, found) if found else ""


def sends(checkout: Path) -> bool:
    """Whether the team sends a finding's text to Jev: `jev.findings` of the base's settings
    file (`settings.load.team_of`)."""
    return team_of(checkout).jev.findings


def checked(context: Context, asks: tuple[Finding, ...], shelf: Shelf) -> Record:
    """`file`'s look before it writes anything: each defect about to get a file of its own
    against every item at the tip and every item another open task's branch adds. The
    refusal names each defect Jev reads as one an item holds, an item of another branch by
    `SLUG:PATH` with its whole text."""
    if not asks or not shelf.every() or not sends(context.workspace.checkout):
        return context.record
    reads = list(jev_reads.of(context.record))
    lines = [found_for(context, one, shelf, reads) for one in asks]
    saved = jev_reads.kept_all(context, tuple(reads))
    named = tuple(filter(None, lines))
    refused = alike.refused(
        named, context.record.task.slug, elsewhere=bool(shelf.elsewhere)
    )
    if refused is not None:
        raise refused
    return saved
