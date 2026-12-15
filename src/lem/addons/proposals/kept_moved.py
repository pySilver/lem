"""The kept items that release 0.4.34 wrote, moved into the backlog folder once
(`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`, decision 7).

The Keep of release 0.4.34 wrote the item of a finding the owner kept into the reviewer's folder
alone, `.lem/state/backlog/NAME`, and the finding in `review/findings.json` names it there. This
release reads a kept item in the backlog folder of the checkout, `docs/backlog`, and its board reads
nothing of the reviewer's folder, so such an item would show nowhere while the judge still counts
its finding as kept. The move writes the item's bytes unchanged at `docs/backlog/NAME`, never over a
file that is there, then names that path in the finding, as this release's Keep writes it; so it
takes each item once, and a move cut off after its write finds its own item there and finishes. The
file in the reviewer's folder stays: the release before reads the kept cause there by its name, and
this release reads it as the Keep's copy (decision 5). The pass's day record keeps the path it
names, as no record is rewritten (`record.py`).

Only a finding that `findings.json` gives as kept with its item in the reviewer's folder moves: an
old proposal file of that folder has no such finding, whatever its head names, and never moves.
Nor does an item whose file there is gone, a link, or no item of its finding, or one that a task
which has not ended holds: that task's landing removes the file, as on the release before. An item
whose name in the backlog folder holds another file stays where it is, and the move says why.

`moved` reads `findings.json` once with no lock, and takes the records' lock,
`reviewer_items.held`, only while a finding waits for the move.
"""

from pathlib import Path, PurePosixPath
from typing import NamedTuple

import msgspec

from lem.addons.proposals import heads, item_files, review_findings
from lem.kernel import files
from lem.records.base import Frozen
from lem.store import reviewer_items

KEPT = "kept"


class Kept(NamedTuple):
    """A finding the owner kept on release 0.4.34: its proposal's name, and the path from the
    checkout of its item in the reviewer's folder."""

    name: str
    path: str

    @property
    def backlog_path(self) -> str:
        """The path from the checkout of its item in the backlog folder."""
        return item_files.kept_path(self.path)


class Moves(Frozen, frozen=True, kw_only=True):
    """What one move did: the path in the backlog folder of each item it moved, and why each
    item it could not move stays."""

    moved: tuple[str, ...] = ()
    refused: tuple[str, ...] = ()


def moved(state: Path) -> Moves:
    """Move each kept item of release 0.4.34 of the state folder `state` into the backlog
    folder of its checkout, under the records' lock."""
    if not waiting(review_findings.read(state)):
        return Moves()
    with reviewer_items.held(state):
        found = review_findings.read(state)
        going = movables(state, found)
        done = tuple(kept for kept in going if copied(state, kept))
        if done:
            review_findings.write(state, renamed(found, done))
    refused = (refusal(kept) for kept in going if kept not in done)
    return Moves(
        moved=tuple(kept.backlog_path for kept in done), refused=tuple(refused)
    )


def movables(state: Path, found: review_findings.Findings) -> tuple[Kept, ...]:
    """Each finding of `found` whose kept item moves."""
    held = held_names(state)
    return tuple(kept for kept in waiting(found) if movable(state, kept, held))


def waiting(found: review_findings.Findings) -> tuple[Kept, ...]:
    """Each finding of `found` the owner kept whose item its record names in the reviewer's
    folder."""
    return tuple(
        Kept(name=one.name, path=one.item_path)
        for one in found.findings
        if one.state == KEPT
        and one.item_path is not None
        and in_reviewers(one.item_path)
    )


def in_reviewers(path: str) -> bool:
    """Whether the path from the checkout `path` is a file of the reviewer's folder."""
    return PurePosixPath(path).parent == PurePosixPath(reviewer_items.FROM_CHECKOUT)


def held_names(state: Path) -> frozenset[str]:
    """The file name of each reviewer's item a task of `state` that has not ended holds."""
    paths = (path for path, _ in item_files.claims_of(state))
    return frozenset(Path(path).name for path in paths)


def movable(state: Path, one: Kept, held: frozenset[str]) -> bool:
    """Whether the item of `one` moves: its file in the reviewer's folder is its item, and no
    task that has not ended holds it."""
    free = Path(one.path).name not in held
    return free and own(item_files.file_of(state, one.path), one.name)


def own(target: Path, name: str) -> bool:
    """Whether the file at `target` is there, no link, and the item of the finding `name`."""
    there = target.is_file() and not target.is_symlink()
    return there and heads.read(target).proposals == (name,)


def target_of(state: Path, one: Kept) -> Path:
    """The file of the item of `one` in the backlog folder of the checkout of `state`."""
    return item_files.item_file(state, one.backlog_path)


def copied(state: Path, kept: Kept) -> bool:
    """Write the bytes of the item of `kept` into the backlog folder, with its folder, only
    while no file has its name there; whether its own item is there now."""
    target = target_of(state, kept)
    target.parent.mkdir(parents=True, exist_ok=True)
    files.write_new(target, item_files.file_of(state, kept.path).read_bytes())
    return own(target, kept.name)


def renamed(
    found: review_findings.Findings, done: tuple[Kept, ...]
) -> review_findings.Findings:
    """The findings of `found`, each of `done` naming its item in the backlog folder."""
    paths = {one.name: one.backlog_path for one in done}
    return msgspec.structs.replace(
        found,
        findings=tuple(changed(one, paths) for one in found.findings),
    )


def changed(
    one: review_findings.Finding, paths: dict[str, str]
) -> review_findings.Finding:
    """The finding `one`, naming the path `paths` gives for it when it gives one."""
    path = paths.get(one.name)
    if path is None or one.state != KEPT:
        return one
    return msgspec.structs.replace(one, item_path=path)


def refusal(one: Kept) -> str:
    """Why the item of `one` stays in the reviewer's folder."""
    return (
        f"the item {one.path} of {one.name} stays there: the file {one.backlog_path} is "
        f"there and is not the item of {one.name}"
    )
