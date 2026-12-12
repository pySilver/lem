"""The git of a feature's sync and of its split, on the model git
(`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md`, task 4; C061 of the merged list).

A sync refuses a worktree with changes no commit holds. Which commit of the worktree a sync takes
is the rule of `sync_tip.brought`, called with origin's branch at A: a builder's commit on top of
A is taken as it is; once origin moved to A2 on another line, a builder's commit is refused as
diverged, the sync's own merge that never reached origin (a merge with the sync's subject whose
tree is the one git makes of its parents) is reset to its first parent and the worktree follows
A2, and a merge with the sync's subject whose tree differs (a builder's resolution) is refused
as diverged with the head and its files as they were. `sync_tip.undone` with no merge resets
nothing. A split pushes nothing when origin has the feature's branch.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT, record
from lem.app.tasks import split_branch, sync_frame, sync_tip
from lem.kernel.errors import Refusal
from lem.model.task import sync as rules
from lem.model.task.sync_stops import Place
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "notes"
BRANCH = f"feature/{SLUG}"
SUBJECT = rules.message("main", BRANCH)


@dataclass(frozen=True)
class Feature:
    """The model git, the sync over it, and origin's branch of the feature at A."""

    git: ModelGit
    sync: sync_frame.Sync
    start: str

    @property
    def head(self) -> str:
        """The feature's branch, which its worktree has checked out."""
        return self.git.branches[BRANCH]

    def on_disk(self) -> dict[str, bytes]:
        """The files of the worktree."""
        return self.git.on_disk(self.sync.place.worktree)

    def moved(self) -> str:
        """A teammate's commit A2 on origin's branch of the feature, fetched."""
        moved = self.git.outside_commit(BRANCH, {"teammate.md": b"theirs\n"})
        self.git.fetch(self.git.checkout)
        return moved

    def own_merge(self) -> str:
        """The sync's merge of origin's base, which moved, into the worktree's branch."""
        self.git.outside_commit("main", {"base.md": b"the base moved\n"})
        self.git.fetch(self.git.checkout)
        made = self.git.merge(self.sync.place.worktree, "origin/main", SUBJECT)
        assert isinstance(made, str), made
        return made


def feature(tmp_path: Path) -> Feature:
    """The feature's branch one commit A over `main`, on origin, and its worktree at A."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    space = workspace(tmp_path)
    main = git.branches["main"]
    tree = {**git.objects[main].tree, "notes.md": b"the notes\n"}
    start = git.store(tree, (main,), "the feature")
    git.branches[BRANCH] = git.remote[BRANCH] = git.fetched[BRANCH] = start
    path = tmp_path / "worktrees" / SLUG
    assert git.worktree_add(tmp_path, path, BRANCH, None) is None
    sync = sync_frame.Sync(
        ports=fake_ports(git, LocalForge(remote=git)),
        workspace=space,
        record=record(SLUG),
        place=Place(slug=SLUG, branch=BRANCH, base="main", worktree=path),
        now=MOMENT,
    )
    return Feature(git=git, sync=sync, start=start)


def builder_commit(found: Feature) -> str:
    """A builder's commit in the worktree, which origin lacks."""
    path = found.sync.place.worktree
    (path / "builder.md").write_bytes(b"the builder's\n")
    made = found.git.commit(path, "the builder's work", ("builder.md",))
    assert isinstance(made, str), made
    return made


def refusal_of(found: Feature, start: str) -> Refusal | str:
    """What `brought` gives or refuses with origin's branch at `start`."""
    try:
        return sync_tip.brought(found.sync, start)
    except Refusal as refused:
        return refused


def test_a_sync_refuses_a_worktree_with_changes_no_commit_holds(tmp_path: Path) -> None:
    found = feature(tmp_path)
    path = found.sync.place.worktree
    (path / ".git").write_text("gitdir: elsewhere\n")
    (path / "notes.md").write_bytes(b"not committed\n")
    with pytest.raises(Refusal) as refused:
        sync_tip.ready(found.sync)
    assert refused.value.code == "dirty", refused.value.why


ROWS = ("builder-on-origin", "builder-apart", "own-merge", "builder-resolution")


@pytest.mark.parametrize("row", ROWS)
def test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit(
    tmp_path: Path, row: str
) -> None:
    found = feature(tmp_path)
    if row == "own-merge":
        found.own_merge()
    elif row == "builder-resolution":
        merge = found.own_merge()
        path = found.sync.place.worktree
        (path / "notes.md").write_bytes(b"the builder's resolution\n")
        resolved = dict(found.git.objects[merge].tree)
        resolved["notes.md"] = b"the builder's resolution\n"
        parents = found.git.objects[merge].parents
        found.git.branches[BRANCH] = found.git.store(resolved, parents, SUBJECT)
    else:
        builder_commit(found)
    head, files = found.head, found.on_disk()
    start = found.start if row == "builder-on-origin" else found.moved()
    made = refusal_of(found, start)
    if row == "builder-on-origin":
        assert made == head, f"the sync took {made}, not the builder's {head}"
        assert found.head == head
    elif row == "own-merge":
        assert made == start, f"the sync gave {made}, not origin's {start}"
        assert found.head == start
        assert found.on_disk() == found.git.objects[start].tree
    else:
        assert isinstance(made, Refusal), f"the sync dropped {head} and gave {made}"
        assert made.code == "diverged", made.why
        assert (found.head, found.on_disk()) == (head, files)


def test_a_sync_with_no_merge_to_take_back_resets_nothing(tmp_path: Path) -> None:
    found = feature(tmp_path)
    head = builder_commit(found)
    sync_tip.undone(found.sync, found.start, None)
    assert found.head == head


def test_a_split_pushes_nothing_when_origin_has_the_features_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = feature(tmp_path)
    builder_commit(found)
    monkeypatch.setattr(split_branch.ports, "bound", lambda _: found.sync.ports)
    remote = dict(found.git.remote)
    pushed = split_branch.pushed(
        found.sync.workspace, found.sync.place.worktree, BRANCH
    )
    assert not pushed
    assert found.git.remote == remote
