"""Prove one correction of a Markdown link against Git's case-sensitive tree.

Only a whole line containing one link to another page in the same folder qualifies.
Require an ordinary file, the same label, a unique destination and one commit.
Read the opt-in from the team's base settings. Never execute the branch's checker.
"""

import re
from typing import TYPE_CHECKING

from lem.app.landing.branch_checks import SETTINGS
from lem.model.landing import merge_careful
from lem.model.landing.propose_facts import small
from lem.settings import files
from lem.settings.team import Team

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.ports.git import GitFacts
    from lem.records.record import Record

PAGE = re.compile(r"docs/[A-Za-z0-9_-]+\.md")
LINK = re.compile(rb"\[([A-Za-z0-9 _-]+)\]\(([A-Za-z0-9_-]+\.md)\)\n?")


def changed(before: bytes, after: bytes) -> tuple[str, str] | None:
    """The old and new names, only when changing that one name explains the entire diff."""
    old = before.splitlines(keepends=True)
    new = after.splitlines(keepends=True)
    if len(old) != len(new):
        return None
    pairs = zip(old, new, strict=True)
    edits = [pair for pair in pairs if pair[0] != pair[1]]
    if len(edits) != 1:
        return None
    return names(*edits[0])


def names(left: bytes, right: bytes) -> tuple[str, str] | None:
    """Match the two lines byte for byte except for the case of the target."""
    old, new = LINK.fullmatch(left), LINK.fullmatch(right)
    if not old or not new:
        return None
    source = old[2].decode()
    target = new[2].decode()
    if source.lower() != target.lower():
        return None
    if old[1] != new[1]:
        return None
    if left.endswith(b"\n") != right.endswith(b"\n"):
        return None
    return f"docs/{source}", f"docs/{target}"


def exact(git: GitFacts, where: Path, world: World, page: str) -> bool:
    """Reject case collisions, symlinks, mode changes, self links and a missing target."""
    tip = world.tip
    if not tip:
        return False
    tree = git.doc_modes(where, world.base)
    current = git.doc_modes(where, tip)
    if tree.get(page) != "100644" or current != tree:
        return False
    pair = changed(
        git.show(where, world.base, page) or b"",
        git.show(where, tip, page) or b"",
    )
    return bool(pair and unique(tree, page, pair))


type Pages = dict[str, str]


def unique(tree: Pages, page: str, pair: tuple[str, str]) -> bool:
    """The old spelling must be absent and exactly one real page must match."""
    old, new = pair
    if old in tree or new == page or tree.get(new) != "100644":
        return False
    matches = [path for path in tree if path.casefold() == old.casefold()]
    return matches == [new]


def allowed(record: Record, world: World) -> bool:
    """Never infer permission for an older task, an owner claim, or a discretionary change."""
    task = record.task
    if not task.autonomous or task.night or task.owner_review or not small(record):
        return False
    if world.feature or world.rules.land != "agent" or merge_careful.careful(record):
        return False
    approvals = task.criteria.approvals
    if len(approvals) != 1 or approvals[0].by != "alone":
        return False
    return len(task.criteria.criteria) == 1 and not task.decisions


def enabled(git: GitFacts, where: Path, world: World) -> bool:
    """A local settings edit alone cannot give permission on the remote base."""
    tables = files.decoded(git.show(where, world.base, SETTINGS), SETTINGS)
    branch = files.converted(tables, Team, SETTINGS).branch
    return (
        branch.fix_link_case
        and branch.land == "agent"
        and branch.base == world.rules.base
    )


def proved(git: GitFacts, where: Path, record: Record, world: World) -> bool:
    """Only the current trusted base can grant this exception."""
    if not world.rules.fix_link_case or not allowed(record, world):
        return False
    tip = world.tip
    if (
        not tip
        or not world.base_in_tip
        or len(git.commits(where, world.base, tip)) != 1
    ):
        return False
    paths = git.changed_paths(where, world.base, tip)
    if len(paths) != 1 or not PAGE.fullmatch(paths[0]):
        return False
    page = paths[0]
    return enabled(git, where, world) and exact(git, where, world, page)
