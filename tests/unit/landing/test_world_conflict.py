"""The world's look at a moved base (`app/landing/world.py`, `in_worktree`): whether git's merge
of the tip onto origin's base has a conflict, asked only of a tip that does not hold that base."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

from fakes.git import ModelGit
from lem.app.landing import world as landing_world
from unit.landing.worlds import world

if TYPE_CHECKING:
    from pathlib import Path


def test_the_world_reads_a_conflict_with_origins_base_only_when_the_tip_lacks_it(
    tmp_path: Path,
) -> None:
    git = ModelGit.init(tmp_path / "repo", {"login.md": b"# Login\n"})
    first = git.remote["main"]
    path = tmp_path / "worktree"
    git.worktree_add(git.checkout, path, "docs/fix-the-login", "main")
    (path / "login.md").write_bytes(b"# The login\n")
    git.commit(path, "docs: the login", ("login.md",))
    ports = Mock()
    ports.git = Mock(wraps=git)

    def seen(base: str) -> tuple[bool, bool]:
        found = landing_world.in_worktree(ports, path, world(base=base))
        return found.base_in_tip, found.base_conflict

    assert seen(first) == (True, False)
    assert ports.git.merge_tree.call_count == 0
    clean = git.outside_commit("main", {"other.md": b"# Another task\n"})
    assert seen(clean) == (False, False)
    clash = git.outside_commit("main", {"login.md": b"# Another login\n"})
    assert seen(clash) == (False, True)
    assert ports.git.merge_tree.call_count == 2
