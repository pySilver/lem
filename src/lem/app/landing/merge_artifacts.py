"""The backlog items, the pictures and the approved load the merge agent reads for a proposal.

An item the tip adds is explained as raised by Jev when it is `worth: later` for a finding that
a review called under the bar, and Jev's newest read of that finding against the bar (no `path`),
under its key (`alike.key_of` of `filing_place.defect_of`), is at the bar or more
(`filing_jev.over`), unless a review's own over call made it (`called_over`). A place of the
landing names the finding by its number. A start over drops the places and uses the numbers again,
so a finding of a round before it is matched by its defect (`items.holds`), which the item's text
holds word for word. Two rounds can name one item, and the record keeps no mark of which one wrote
the file, so an entry gives each finding that passes, the oldest first, each with its own score. The
entry's rule names the real use a finding cites, for the merge agent to open. Only saved facts are
read: no judge, no agent and no write.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import backlog, propose_items
from lem.model.criteria import load_part
from lem.model.landing import (
    alike,
    filing_jev,
    filing_marks,
    filing_place,
    items,
    propose_jev,
)
from lem.model.task import media
from lem.records.base import Frozen, Sha

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.records.landing.propose import Proposed
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Finding, JevRead
    from lem.records.task import Task

# The board's picture types (`tools/board-kit/entry.js`, PICTURE), as the pair rule names them.
PICTURES = media.BOARD
# The rule of Lem's filing that raised an item whose findings cite no real use, with the bar of
# `propose_jev.OVER_AT`: a release that asked for no citation filed it.
RULE = (
    "Lem's filing writes a finding that the review called too small to file as a "
    f"`worth: later` item when Jev scores it at {propose_jev.OVER_AT} or more"
)
# The rule that raises an item now (`filing_jev.raises`), with what its finding cites.
CITED_RULE = f"{RULE} and its run cites a record of a real use: {{0}}"
# The id of a finding of a round before a start over, whose number a later finding can have too.
EARLIER = "{0} of a review before the landing started over"


class Sighting(Frozen, frozen=True, kw_only=True):
    """A finding that a raised item holds: its id (`EARLIER` for a round before a start over),
    place and title as its review gave them, and Jev's saved score of it against the bar."""

    finding: str
    where: str
    title: str
    score: float


class Raised(Frozen, frozen=True, kw_only=True):
    """An item the tip adds that Jev raised: its path, each finding of it that passes the
    rule, and the rule's words. Each key is required, since a record leaves out a default."""

    path: str
    findings: tuple[Sighting, ...]
    rule: str


def items_of(context: Context, proposed: Proposed) -> tuple[str, ...]:
    """Each item the proposed tip adds to the backlog, whoever filed it."""
    git, worktree = context.ports.git, context.worktree
    since = git.merge_base(worktree, proposed.base, proposed.tip) or proposed.base
    span = (since, proposed.tip)
    paths = git.diff_stat(worktree, *span).paths
    return tuple(
        sorted(filed.path for filed in propose_items.added(git, worktree, span, paths))
    )


def against_bar(reads: tuple[JevRead, ...], key: str) -> JevRead | None:
    """Jev's newest read against the bar under `key`; a comparison with an item has a path
    and is never one."""
    to_bar = [one for one in reads if one.path is None]
    own = [one for one in to_bar if one.key == key]
    return own[-1] if own else None


def before(landing: Landing, held: items.BacklogItem | None) -> Iterator[Finding]:
    """Each finding of the rounds before a start over whose defect the `worth: later` item
    `held` holds, its id in the words of `EARLIER`."""
    if held is None or held.worth != filing_place.LATER:
        return
    for review in landing.archived:
        for finding in review.findings if review.answered else ():
            if items.holds(held, filing_place.defect_of(finding)):
                yield replace(finding, id=EARLIER.format(finding.id))


def placed(landing: Landing, path: str) -> Iterator[Finding]:
    """Each finding that a place of the landing files as the `worth: later` item at `path`, as
    the newest review that holds it gave it, in the order of the places."""
    for place in landing.filed:
        if (place.path, place.disposition, place.worth) == (path, "item", "later"):
            found = filing_marks.found_by(landing, place.finding)
            if found is not None:
                yield found[1]


def called_over(landing: Landing, finding: Finding, read: JevRead) -> bool:
    """Whether a review had called the defect of a finding with no citation over the bar when
    Jev read it: that call made the item, and Jev's read alone would not have."""
    return filing_jev.citation(finding.what) is None and any(
        one.against == "over" and filing_marks.alike(one, finding)
        for review in (*landing.archived, *landing.reviews)
        if review.answered and review.at <= read.at
        for one in review.findings
    )


def sighting(landing: Landing, finding: Finding) -> Sighting | None:
    """The finding with Jev's score when its review called it under the bar and Jev read it
    over the bar, and no over call made its item (`called_over`); else None."""
    if finding.against != "under":
        return None
    read = against_bar(landing.jev, alike.key_of(filing_place.defect_of(finding)))
    if read is None or read.score is None or not filing_jev.over(read):
        return None
    if called_over(landing, finding, read):
        return None
    return Sighting(
        finding=finding.id, where=finding.where, title=finding.title, score=read.score
    )


def rule_of(raised: tuple[Finding, ...]) -> str:
    """The rule that raised an item, with each real use its findings cite, once each; the rule
    with no citation when they cite none."""
    cited = filter(None, (filing_jev.citation(one.what) for one in raised))
    uses = ", ".join(dict.fromkeys(cited))
    return CITED_RULE.format(uses) if uses else RULE


def raised_at(
    landing: Landing, path: str, held: items.BacklogItem | None
) -> Raised | None:
    """The entry of the item at `path`, whose text reads as `held`, with each finding of it
    that passes the rule, those from before a start over first; None when Jev raised no item
    there."""
    sighted = partial(sighting, landing)
    found = (*before(landing, held), *placed(landing, path))
    raised = tuple(filter(sighted, found))
    if not raised:
        return None
    findings = tuple(filter(None, map(sighted, raised)))
    return Raised(path=path, findings=findings, rule=rule_of(raised))


def raised_of(
    context: Context, landing: Landing, tip: Sha, paths: tuple[str, ...]
) -> tuple[Raised, ...]:
    """One entry for each item path of `paths` that Jev raised, in their order, with each
    item's text as `tip` has it."""
    git, worktree = context.ports.git, context.worktree
    entries = (
        raised_at(landing, path, backlog.read_at(git, worktree, tip, path))
        for path in paths
    )
    return tuple(filter(None, entries))


def pictures_of(folder: Path) -> tuple[str, ...]:
    """Each visible picture under `media/`, by its path from the task's folder."""
    pictures = (
        path.relative_to(folder)
        for path in (folder / "media").rglob("*")
        if path.is_file() and path.suffix.lower() in PICTURES
    )
    return tuple(
        sorted(
            str(path)
            for path in pictures
            if not any(part.startswith(".") for part in path.parts)
        )
    )


def load_of(task: Task) -> str | None:
    """The load the owner approved, from the task's newest approval (`load_part.py`)."""
    return load_part.approved(task)
