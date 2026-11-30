"""Where the tip stands to origin's base: whether it holds it, and, for a tip that does not,
whether git's merge of the tip onto it has a conflict (`model/landing/base.py`, `moved`). The
merge is asked only of a tip that does not hold the base, so a task whose base did not move
pays no call."""

from typing import TYPE_CHECKING

from lem.ports.git_facts import Conflict

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import Git


def seen(git: Git, path: Path, base: str, tip: str) -> tuple[bool, bool]:
    """Whether the tip holds origin's base, and whether git's merge of the tip onto it has a
    conflict; neither with no base."""
    if not base:
        return False, False
    if git.is_ancestor(path, base, tip):
        return True, False
    return False, isinstance(git.merge_tree(path, base, tip), Conflict)
