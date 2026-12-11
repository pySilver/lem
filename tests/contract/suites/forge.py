"""The contract of the `Forge` port: what every implementation does, `LocalForge` now and the
`gh` adapter when `land-propose` builds it (against a scratch repository, trial S3).

A test file subclasses `ForgeContract` as `Test...` and gives `world`: a forge over a remote
with one commit on `main`, a hand that pushes a branch as someone else, and a look at a branch of
the remote that does not go through the forge. A forge that merges
through a queue gives `MergeTaken` where these cases expect `MergeDone`; `settle` then finishes
the merge, as the queue would.
"""

from typing import TYPE_CHECKING, Protocol

from lem.ports.forge_facts import MergeDenied, MergeOutcome, MergeText

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.forge import Forge


def no_count() -> None:
    """No merge line in a case of the forge alone: the merge itself counts in Lem."""


TEXT = MergeText(subject="Fix the login", body="The login works again.")


class ForgeWorld(Protocol):
    """A forge for one case."""

    @property
    def forge(self) -> Forge: ...

    def push(self, branch: str, files: dict[str, bytes | None]) -> str: ...
    def head(self, branch: str) -> str | None: ...
    def settle(self, number: int, outcome: MergeOutcome) -> MergeOutcome: ...


class ForgeContract:
    """The cases every implementation of `Forge` passes."""

    def world(self, folder: Path) -> ForgeWorld:
        """A fresh forge in `folder`."""
        raise NotImplementedError

    def test_a_merge_with_a_head_that_moved_is_refused_and_merges_nothing(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        reviewed = world.push("fix-the-login", {"a.txt": b"a\n"})
        opened = world.forge.open_pull("fix-the-login", "main", "Fix", "body")
        world.push("fix-the-login", {"a.txt": b"moved\n"})
        refused = world.forge.merge(
            opened.number, reviewed, "squash", TEXT, at_call=no_count
        )
        assert isinstance(refused, MergeDenied)
        assert refused.kind == "tip"
        assert world.forge.pull(opened.number).state == "open"

    def test_a_branch_copy_is_deleted_only_at_the_commit_named(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        first = world.push("fix-the-login", {"a.txt": b"a\n"})
        second = world.push("fix-the-login", {"a.txt": b"b\n"})
        assert not world.forge.delete_ref("refs/heads/fix-the-login", first)
        assert world.head("fix-the-login") == second
        assert world.forge.delete_ref("refs/heads/fix-the-login", second)
        assert world.head("fix-the-login") is None
