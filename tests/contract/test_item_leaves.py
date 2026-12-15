"""The untracked backlog item a landed task started from, at that task's cleanup
(`docs/plans/2026-12-15-untracked-item-leaves-with-its-task.md`, tasks 1 and 2, criteria 1 to
3), on real git in a throwaway repository with Lem's git adapter bound to it: whether git tracks
the item is a fact only git's index shows.

Each case opens the task from the item with the open's own code (`app/tasks/open.py`), which
keeps the copy of the item's bytes at the open, `item-at-open.md` (task 1). It then records the
task as landed, with its worktree and branches gone already, so that the cleanup removes nothing
of git's, and drives `clean.act` (task 2). An item that stays is named by the cleanup's journal
line (`StateNoted`, the task's status `landed`), which the case reads by the item's path, never
by its words.

Where git folds case (`core.ignorecase`, which git sets at its init on such a disk), the path
the owner typed in another case opens the tracked item, and git's read must name it tracked, so
that neither the open keeps a copy of it nor the cleanup removes it (review 1, must-fix 1). The
case sets `core.ignorecase` itself, so that it reads the same on every disk.
"""

from functools import partial
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env, local_checkout, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters.git_cli import GitCli
from lem.app import wiring
from lem.app.landing import clean, frame
from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.records.journal.task import StateNoted
from lem.store import tasks
from unit.landing.worlds import MERGED, OPENED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

ITEM = "docs/backlog/slow-release-tests.md"
NAME = "slow-release-tests.md"
BODY = (
    b"---\nworth: later\nwhere: tests/release\nadded: 2026-12-15\n---\n"
    b"# The release tests are slow\n\nThe release level takes four minutes.\n"
)
EDIT = b"Also the journey tests.\n"


class SavedWhileRead(GitCli):
    """Lem's git adapter, with the owner's edit of the item saved while the cleanup asks git
    whether it tracks the item: after the cleanup read the item's bytes, before it acts."""

    def tracked(self, where: Path, path: str) -> bool:
        found = super().tracked(where, path)
        write(where, {ITEM: BODY + EDIT})
        return found


def as_landed(made: Record, opened: Record) -> Record:
    """The landed task `made`, with the backlog item the open recorded."""
    return replace(made, task=replace(made.task, backlog_item=opened.task.backlog_item))


def landed(tmp_path: Path, git: type[GitCli] = GitCli) -> frame.Context:
    """A main checkout on `main` that holds the item, which git does not track, a task opened
    from it, and the context of the cleanup of that task once it landed, with `git` as Lem's
    git adapter."""
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"The release.\n"})
    space = workspace(repo.checkout)
    write(repo.checkout, {ITEM: BODY})
    made = task("landed", **{**OPENED, "phase": "merged", "merged": MERGED})
    asked = Asked(
        slug=made.task.slug, ask="the release tests are slow", backlog_item=ITEM
    )
    opening.opened(repo.checkout, asked)
    stored = tasks.applied(space.state, made.task.slug, partial(as_landed, made))
    ports = wiring.Ports(
        git=git(environ=git_env()),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    gone = world(tip=None, tree=None, local=None, remote=None)
    return frame.Context(ports=ports, workspace=space, record=stored, world=gone)


def backlog(context: frame.Context) -> list[str]:
    """The names in the main checkout's backlog folder, its hidden ones too."""
    folder = context.workspace.checkout / "docs" / "backlog"
    return sorted(path.name for path in folder.iterdir())


def item_lines(context: frame.Context) -> list[str]:
    """The status of each journal line of the task that names the item."""
    after = tasks.read(context.workspace.state, context.record.task.slug)
    return [
        entry.status
        for entry in after.journal
        if isinstance(entry, StateNoted) and entry.line and ITEM in entry.line
    ]


def test_the_cleanup_of_a_landed_task_removes_its_unchanged_untracked_item(
    tmp_path: Path,
) -> None:
    context = landed(tmp_path)
    clean.act(context)
    assert not (context.workspace.checkout / ITEM).exists(), "the item stayed"
    assert backlog(context) == [], "the removal left a file in the backlog folder"


@pytest.mark.parametrize(
    "during", [False, True], ids=["before-the-cleanup", "while-the-cleanup-reads-git"]
)
def test_an_item_the_owner_changed_after_the_open_stays_with_his_change(
    tmp_path: Path, *, during: bool
) -> None:
    context = landed(tmp_path, SavedWhileRead if during else GitCli)
    if not during:
        write(context.workspace.checkout, {ITEM: BODY + EDIT})
    clean.act(context)
    assert item_lines(context) == ["landed"], "the cleanup says nothing of the item"
    assert backlog(context) == [NAME]
    assert (context.workspace.checkout / ITEM).read_bytes() == BODY + EDIT


def test_an_item_the_owner_committed_stays_after_the_cleanup(tmp_path: Path) -> None:
    context = landed(tmp_path)
    checkout = context.workspace.checkout
    run_git(checkout, "add", "--", ITEM)
    run_git(checkout, "commit", "--quiet", "--message", "docs(backlog): the item")
    clean.act(context)
    assert item_lines(context) == ["landed"], "the cleanup says nothing of the item"
    assert backlog(context) == [NAME]
    assert run_git(checkout, "status", "--porcelain", "--", ITEM) == ""


def test_an_item_git_tracks_reads_as_tracked_in_another_case_where_git_folds_case(
    tmp_path: Path,
) -> None:
    checkout = local_checkout(tmp_path, {ITEM: BODY})
    run_git(checkout, "config", "core.ignorecase", "true")
    typed = "docs/backlog/Slow-Release-Tests.md"
    assert GitCli(environ=git_env()).tracked(checkout, typed), (
        "the tracked item reads as untracked in the case the owner typed"
    )
