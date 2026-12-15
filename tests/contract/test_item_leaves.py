"""The untracked backlog item a landed task started from, at that task's cleanup
(`docs/plans/2026-12-15-untracked-item-leaves-with-its-task.md`, task 2, criteria 1 to 3), on
real git in a throwaway repository with Lem's git adapter bound to it: whether git tracks the
item is a fact only git's index shows.

Each case drives `clean.act` on a landed task whose worktree and branches are gone already, so
that the cleanup removes nothing of git's, and whose task directory holds `item-at-open.md`, the
copy of the item's bytes that the open keeps (task 1); the case writes that copy itself. An item
that stays is named by the cleanup's journal line (`StateNoted`, the task's status `landed`),
which the case reads by the item's path, never by its words.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.app import wiring
from lem.app.landing import clean, frame
from lem.ports.place import Place
from lem.records.journal.task import StateNoted
from lem.store import places, tasks
from unit.landing.worlds import MERGED, OPENED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

ITEM = "docs/backlog/slow-release-tests.md"
NAME = "slow-release-tests.md"
BODY = (
    b"---\nworth: later\nwhere: tests/release\nadded: 2026-12-15\n---\n"
    b"# The release tests are slow\n\nThe release level takes four minutes.\n"
)
EDIT = b"Also the journey tests.\n"
COPY = "item-at-open.md"


def landed(tmp_path: Path) -> frame.Context:
    """A main checkout on `main` that holds the item, which git does not track, and the context
    of the cleanup of a landed task opened from it, whose task directory holds the copy of the
    item's bytes at its open."""
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"The release.\n"})
    space = workspace(repo.checkout)
    write(repo.checkout, {ITEM: BODY})
    made = task("landed", **{**OPENED, "phase": "merged", "merged": MERGED})
    made = replace(made, task=replace(made.task, backlog_item=ITEM))
    stored = tasks.create(space.state, made)
    (places.task_folder(space.state, stored.task.slug) / COPY).write_bytes(BODY)
    place = Place(checkout=repo.checkout, home=tmp_path / "home", environ=git_env())
    ports = wiring.Ports(
        git=git_cli.bind(place),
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


def test_an_item_the_owner_changed_after_the_open_stays_with_his_change(
    tmp_path: Path,
) -> None:
    context = landed(tmp_path)
    write(context.workspace.checkout, {ITEM: BODY + EDIT})
    clean.act(context)
    assert (context.workspace.checkout / ITEM).read_bytes() == BODY + EDIT
    assert backlog(context) == [NAME]
    assert item_lines(context) == ["landed"], "the cleanup says nothing of the item"


def test_an_item_the_owner_committed_stays_after_the_cleanup(tmp_path: Path) -> None:
    context = landed(tmp_path)
    checkout = context.workspace.checkout
    run_git(checkout, "add", "--", ITEM)
    run_git(checkout, "commit", "--quiet", "--message", "docs(backlog): the item")
    clean.act(context)
    assert (checkout / ITEM).read_bytes() == BODY
    assert run_git(checkout, "status", "--porcelain", "--", ITEM) == ""
    assert item_lines(context) == ["landed"], "the cleanup says nothing of the item"
