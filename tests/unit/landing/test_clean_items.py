"""The backlog items a dropped task's branch adds that never landed, named at `lem land clean`
(`app/landing/clean_items.py`, `model/landing/clean_items.py`): the branch's tip and origin's
base of the cleanup's own world, the item's text against the base's at its path, and with no
base no item named (`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, criterion 7)."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import clean, clean_items, cleanup_world, frame
from lem.model.landing import clean_items as unlanded
from lem.model.landing.clean import Sweep
from lem.store import places, tasks
from unit.landing.worlds import MOMENT
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.record import Record
    from lem.store.places import Workspace

SLUG = "red-check"
BRANCH = f"feat/{SLUG}"
ITEM = "docs/backlog/the-red-check-reads-a-folder-as-missing.md"
TEXT = (
    b"---\nworth: later\nwhere: src/check.py\nadded: 2026-11-29\n---\n"
    b"# The red check reads a folder as missing\n\nA folder is read as a missing file.\n"
)
OTHER_TEXT = TEXT.replace(b"A folder is read", b"A link is read")
NOTE = "docs/backlog/README"
KEPT = Sweep(worktree=False, branch=False)


def repository(
    tmp_path: Path, settings: str | None = None
) -> tuple[ModelGit, Workspace]:
    """A checkout whose `main` holds one file on origin, Lem set up in it."""
    git = ModelGit.init(tmp_path, {"src/check.py": b"check\n"})
    where = workspace(tmp_path) if settings is None else workspace(tmp_path, settings)
    return git, where


def cut(git: ModelGit, files: dict[str, bytes]) -> str:
    """The task's local branch, cut from origin's `main` as last fetched, with one commit."""
    parent = git.fetched["main"]
    tree = {**git.objects[parent].tree, **files}
    git.branches[BRANCH] = git.store(tree, (parent,), f"change {', '.join(files)}")
    return git.branches[BRANCH]


def landed_on_base(git: ModelGit, files: dict[str, bytes]) -> None:
    """Another task's squash on origin's `main`, fetched."""
    git.outside_commit("main", dict(files))
    git.fetch(git.checkout)


def cleanup_of(git: ModelGit, where: Workspace, record: Record) -> World:
    """The world of the ended task's cleanup, from this machine's git alone."""
    return cleanup_world.ended_cleanup(Mock(git=git), where, record, MOMENT)


def named(git: ModelGit, where: Workspace, record: Record) -> unlanded.Unlanded | None:
    """The items `lem land clean` names for the task of `record`, its branch kept."""
    found = cleanup_of(git, where, record)
    return clean_items.read(git, where.checkout, record, found, KEPT)


def test_a_dropped_tasks_branch_names_the_item_it_adds_that_never_landed(
    tmp_path: Path,
) -> None:
    git, where = repository(tmp_path)
    record = made(where, SLUG, status="dropped", branch=BRANCH)
    cut(git, {ITEM: TEXT, NOTE: b"no item here\n", "src/check.py": b"fixed\n"})
    found = named(git, where, record)
    assert found == unlanded.Unlanded(held_in=BRANCH, base="main", paths=(ITEM,))
    assert unlanded.said(found) == (
        f"{BRANCH} adds backlog items that origin/main does not hold: {ITEM}; the owner "
        f"keeps one with git restore --source {BRANCH} -- PATH in a checkout of the base, "
        "and a commit"
    )


def test_a_landed_task_and_a_dropped_task_with_no_item_name_none(
    tmp_path: Path,
) -> None:
    git, where = repository(tmp_path)
    landed = made(where, SLUG, status="landed", branch=BRANCH)
    cut(git, {ITEM: TEXT})
    assert named(git, where, landed) is None
    git, where = repository(tmp_path / "none")
    dropped = made(where, SLUG, status="dropped", branch=BRANCH)
    cut(git, {"src/check.py": b"fixed\n"})
    assert named(git, where, dropped) is None
    assert unlanded.said(None) is None


def test_an_item_the_base_got_from_another_task_with_the_same_text_is_not_named(
    tmp_path: Path,
) -> None:
    git, where = repository(tmp_path)
    record = made(where, SLUG, status="dropped", branch=BRANCH)
    cut(git, {ITEM: TEXT})
    landed_on_base(git, {ITEM: TEXT})
    assert named(git, where, record) is None


def test_an_item_whose_path_the_base_holds_with_another_text_is_named(
    tmp_path: Path,
) -> None:
    git, where = repository(tmp_path)
    record = made(where, SLUG, status="dropped", branch=BRANCH)
    cut(git, {ITEM: TEXT})
    landed_on_base(git, {ITEM: OTHER_TEXT})
    found = named(git, where, record)
    assert found is not None
    assert found.paths == (ITEM,)


@pytest.mark.parametrize(
    ("feature", "why"),
    [
        (None, "its base is not known, since its feature names no branch that reads"),
        ("feature/save-items", "its base origin/feature/save-items is not here"),
    ],
)
def test_a_part_with_no_base_names_no_item_and_says_why(
    tmp_path: Path, feature: str | None, why: str
) -> None:
    git, where = repository(tmp_path)
    made(where, "save-items", branch=feature)
    record = made(where, SLUG, status="dropped", branch=BRANCH)
    record = replace(record, task=replace(record.task, part_of="save-items"))
    cut(git, {ITEM: TEXT})
    found = named(git, where, record)
    assert found == unlanded.Unlanded(held_in=BRANCH, base=feature or "", unread=why)
    assert unlanded.said(found) == (
        f"Lem names no backlog item that {BRANCH} adds: {why}; {BRANCH} keeps its commits"
    )


def test_the_ref_that_keeps_the_items_is_the_branch_its_tip_or_origins_copy(
    tmp_path: Path,
) -> None:
    git, where = repository(tmp_path)
    record = made(where, SLUG, status="dropped", branch=BRANCH)
    tip = cut(git, {ITEM: TEXT})
    found = cleanup_of(git, where, record)
    assert unlanded.holder(found, KEPT) == BRANCH
    assert unlanded.holder(found, replace(KEPT, branch=True)) == tip
    copy = replace(found, local=None, remote=tip)
    assert unlanded.holder(copy, KEPT) == f"origin/{BRANCH}"
    assert unlanded.holder(replace(copy, remote=None), KEPT) is None


def test_lem_land_clean_names_the_item_before_the_branch_goes_and_keeps_the_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, where = repository(tmp_path)
    made(where, SLUG, status="dropped", branch=BRANCH)
    cut(git, {ITEM: TEXT})
    monkeypatch.setattr(frame, "bound", lambda workspace: Mock(git=git))
    envelope = clean.run(where.checkout, SLUG)
    assert envelope.say is not None
    assert envelope.say.startswith(f"{BRANCH} adds backlog items that origin/main")
    assert envelope.outcome is not None
    assert b'"unlanded":{"held_in":"feat/red-check","base":"main","paths":[' in bytes(
        envelope.outcome
    )
    landing = read(where, SLUG).landing
    assert landing is not None
    assert landing.cleaned is not None
    stored = places.task_folder(where.state, SLUG) / tasks.RECORD
    assert b"unlanded" not in stored.read_bytes()
