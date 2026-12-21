"""The backlog items, the pictures and the approved load the merge agent reads for a proposal.

An item the tip adds is explained as raised by Jev when the record shows three facts: a place
files a finding as an item at its path with `worth: later`, the newest review that holds the
finding called it under the bar, and Jev's newest read of that finding against the bar (no
`path`), under its key (`alike.key_of` of `filing_place.defect_of`), is at the bar or more
(`filing_jev.over`). Two rounds can name one item, and the record keeps no mark of which place
wrote the file, so an entry gives each finding that passes, in the order of the places, each
with its own score. Only saved facts are read: no judge, no agent and no write.
"""

from typing import TYPE_CHECKING

from lem.app.landing import propose_items
from lem.model.criteria import load_part
from lem.model.landing import alike, filing_jev, filing_marks, filing_place, propose_jev
from lem.model.task import media
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.records.landing.propose import Proposed
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Filed, JevRead
    from lem.records.task import Task

# The board's picture types (`tools/board-kit/entry.js`, PICTURE), as the pair rule names them.
PICTURES = media.BOARD
# The rule of Lem's filing that raises an item, as it holds in every repository
# (`filing_jev.over`), with the bar of `propose_jev.OVER_AT`.
RULE = (
    "Lem's filing writes a finding that the review called too small to file as a "
    f"`worth: later` item when Jev scores it at {propose_jev.OVER_AT} or more"
)


class Sighting(Frozen, frozen=True, kw_only=True):
    """A finding that a raised item holds: its id, place and title as the newest review that
    holds it gave them, and Jev's saved score of it against the bar."""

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


def sighting(landing: Landing, place: Filed) -> Sighting | None:
    """The finding of `place` when the place files it as a `worth: later` item, the newest
    review that holds it called it under the bar, and Jev read it over the bar; else None."""
    if place.disposition != "item" or place.worth != "later" or not place.path:
        return None
    found = filing_marks.found_by(landing, place.finding)
    if found is None or found[1].against != "under":
        return None
    finding = found[1]
    read = against_bar(landing.jev, alike.key_of(filing_place.defect_of(finding)))
    if read is None or read.score is None or not filing_jev.over(read):
        return None
    return Sighting(
        finding=finding.id, where=finding.where, title=finding.title, score=read.score
    )


def raised_of(landing: Landing, paths: tuple[str, ...]) -> tuple[Raised, ...]:
    """One entry for each item path of `paths` that Jev raised, in their order, with each
    finding of `landing.filed` at that path that passes the rule, in the order of the places."""
    seen = [
        (place.path, sight)
        for place in landing.filed
        if (sight := sighting(landing, place)) is not None
    ]
    made = (
        Raised(
            path=path,
            findings=tuple(sight for at, sight in seen if at == path),
            rule=RULE,
        )
        for path in paths
    )
    return tuple(one for one in made if one.findings)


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
