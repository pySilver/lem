"""The contract of the `Forge` port: what every implementation does, `LocalForge` and the `gh`
adapter (`test_forge_gh.py`, against the stand-in for `gh`; trial S3, against a scratch
repository on GitHub, did not run).

A test file subclasses `ForgeContract` as `Test...` and gives `world`: a forge over a remote
with one commit on `main`, a hand that pushes a branch as someone else, and a look at a branch of
the remote that does not go through the forge. A forge that merges
through a queue gives `MergeTaken` where these cases expect `MergeDone`; `settle` then finishes
the merge, as the queue would.
"""

from typing import TYPE_CHECKING, Protocol

import pytest

from lem.model.landing.autonomous import LABEL
from lem.ports.forge_facts import MergeDenied, MergeDone, MergeOutcome, MergeText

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

    def test_an_opened_pull_request_is_found_by_its_branch_with_its_head(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        head = world.push("fix-the-login", {"a.txt": b"a\n"})
        opened = world.forge.open_pull("fix-the-login", "main", "Fix the login", "body")
        assert (opened.state, opened.head, opened.base) == ("open", head, "main")
        found = world.forge.find_pulls("fix-the-login", "main")
        assert [(pull.number, pull.head) for pull in found] == [(opened.number, head)]
        assert world.forge.find_pulls("fix-the-login", "elsewhere") == ()
        assert world.forge.pull(opened.number).url == opened.url
        assert opened.author
        assert world.forge.pull(opened.number).author == opened.author
        assert world.forge.repo().name.count("/") == 1

    def test_the_open_pull_requests_into_a_branch_are_each_one_with_that_base(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        world.push("feature/x", {"f.txt": b"f\n"})
        world.push("docs/part", {"p.txt": b"p\n"})
        world.push("docs/other", {"o.txt": b"o\n"})
        into = world.forge.open_pull("docs/part", "feature/x", "A part", "body")
        world.forge.open_pull("docs/other", "main", "Another", "body")
        found = world.forge.pulls_into("feature/x")
        assert [(pull.number, pull.base) for pull in found] == [
            (into.number, "feature/x")
        ]
        assert world.forge.pulls_into("feature/y") == ()

    def test_a_pull_requests_head_follows_its_branch(self, tmp_path: Path) -> None:
        world = self.world(tmp_path)
        world.push("fix-the-login", {"a.txt": b"a\n"})
        opened = world.forge.open_pull("fix-the-login", "main", "Fix", "body")
        moved = world.push("fix-the-login", {"a.txt": b"b\n"})
        assert world.forge.pull(opened.number).head == moved

    def test_its_title_changes_and_a_second_one_for_the_branch_is_refused(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        world.push("fix-the-login", {"a.txt": b"a\n"})
        opened = world.forge.open_pull("fix-the-login", "main", "Fix", "body")
        updated = world.forge.update_pull(opened.number, "Fixed", "new body")
        assert (updated.title, updated.body) == ("Fixed", "new body")
        assert world.forge.pull(opened.number).body == "new body"
        alone = world.forge.update_pull(opened.number, None, "the body alone")
        assert (alone.title, alone.body) == ("Fixed", "the body alone")
        with pytest.raises(Exception, match="already exists"):
            world.forge.open_pull("fix-the-login", "main", "Again", "body")

    def test_a_label_given_at_the_open_or_an_edit_is_reported_and_none_is_removed(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        world.push("fix-the-login", {"a.txt": b"a\n"})
        world.push("docs/other", {"o.txt": b"o\n"})
        labelled = world.forge.open_pull(
            "fix-the-login", "main", "Fix", "body", labels=(LABEL,)
        )
        assert labelled.labels == ("autonomous",)
        assert world.forge.pull(labelled.number).labels == ("autonomous",)
        (found,) = world.forge.find_pulls("fix-the-login", "main")
        assert found.labels == ("autonomous",)
        again = world.forge.update_pull(labelled.number, None, "body", labels=(LABEL,))
        assert again.labels == ("autonomous",)
        kept = world.forge.update_pull(labelled.number, "Fixed", "the body alone")
        assert kept.labels == ("autonomous",)
        plain = world.forge.open_pull("docs/other", "main", "Other", "body")
        assert plain.labels == ()
        edited = world.forge.update_pull(plain.number, None, "body", labels=(LABEL,))
        assert edited.labels == ("autonomous",)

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

    def test_a_merge_at_the_head_merges_and_reports_the_head_and_destination(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        head = world.push("fix-the-login", {"a.txt": b"a\n"})
        base = world.head("main")
        opened = world.forge.open_pull("fix-the-login", "main", "Fix", "body")
        outcome = world.settle(
            opened.number,
            world.forge.merge(opened.number, head, "squash", TEXT, at_call=no_count),
        )
        assert isinstance(outcome, MergeDone)
        assert outcome.merged_head == head
        assert outcome.base_parent == base
        merged = world.forge.pull(opened.number)
        assert (merged.state, merged.base, merged.merged_head) == (
            "merged",
            "main",
            head,
        )
        assert (merged.merge_commit, merged.base_parent) == (outcome.commit, base)
        assert world.head("main") == outcome.commit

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

    def test_a_comment_goes_with_its_picture_is_listed_with_its_author_and_goes_by_its_id(
        self, tmp_path: Path
    ) -> None:
        world = self.world(tmp_path)
        world.push("fix-the-login", {"a.txt": b"a\n"})
        opened = world.forge.open_pull("fix-the-login", "main", "Fix the login", "body")
        picture = tmp_path / "explainer.png"
        picture.write_bytes(b"\x89PNG\r\n\x1a\n")
        body = "<!-- lem-explainer abc 1 -->\nThe explainer page."
        world.forge.comment(opened.number, body, picture, "The explainer page")
        world.forge.comment(opened.number, "second", picture, "The explainer page")
        found = world.forge.comments(opened.number)
        assert [one.body.splitlines()[0] for one in found] == [
            body.splitlines()[0],
            "second",
        ]
        assert {one.author for one in found} == {world.forge.signed_in()}
        world.forge.delete_comment(found[0].id)
        assert [one.id for one in world.forge.comments(opened.number)] == [found[1].id]
