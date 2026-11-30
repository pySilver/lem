"""`lem task overlaps` (`app/tasks/overlaps.py`): each other open task whose branch changes a
file of the call, with its stage, the files in common and the lines its branch changes in each;
a task that ended, one with no branch, one whose branch the open named and no worktree made yet,
and one that shares no file are left out; one whose branch or base does not read is named with
the reason
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, criteria 1 to 3)."""

from typing import TYPE_CHECKING

import pytest

from fakes.git import ModelGit
from lem.app.tasks import overlaps
from lem.kernel.errors import Refusal
from lem.ports.git_facts import Lines
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

OWN = "export-dates"
OTHER = "gift-note"
OTHER_BRANCH = f"feat/{OTHER}"
EXPORT = "shop/export.py"
REPORT = "shop/report.py"
INVOICE = "shop/invoice.py"
ASKED = (EXPORT, REPORT)
EXPORT_BODY = b"def columns():\n    name = 1\n    total = 2\n    return name, total\n"
FILES = {EXPORT: EXPORT_BODY, REPORT: b"report\n", INVOICE: b"invoice\n"}
GIFT_EXPORT = EXPORT_BODY.replace(b"total = 2\n", b"total = 2\n    gift = 3\n")


def world(tmp_path: Path) -> tuple[ModelGit, Workspace]:
    """A checkout whose `main` holds `FILES` on origin, and the own task, building. The model
    lays its files first, since it removes every other file of the checkout."""
    git = ModelGit.init(tmp_path, dict(FILES))
    where = workspace(tmp_path)
    made(where, OWN, status="building", branch=f"feat/{OWN}")
    return git, where


def cut(git: ModelGit, branch: str, files: dict[str, bytes]) -> str:
    """A local `branch` cut from origin's `main` as last fetched, with one commit of `files`."""
    parent = git.fetched["main"]
    tree = {**git.objects[parent].tree, **files}
    git.branches[branch] = git.store(tree, (parent,), f"change {', '.join(files)}")
    return git.branches[branch]


def test_another_open_task_on_a_file_of_the_call_is_named_with_its_lines(
    tmp_path: Path,
) -> None:
    git, where = world(tmp_path)
    made(where, OTHER, status="building", branch=OTHER_BRANCH)
    cut(git, OTHER_BRANCH, {EXPORT: GIFT_EXPORT})
    assert overlaps.found(git, where, OWN, ASKED) == (
        overlaps.Met(
            slug=OTHER,
            status="building",
            branch=OTHER_BRANCH,
            files=(
                overlaps.Shared(
                    path=EXPORT,
                    lines=(Lines(first=3, last=3, function="def columns():"),),
                ),
            ),
        ),
    )


def test_an_ended_task_one_with_no_branch_and_one_on_other_files_are_not_named(
    tmp_path: Path,
) -> None:
    git, where = world(tmp_path)
    made(where, OTHER, status="landed", branch=OTHER_BRANCH)
    cut(git, OTHER_BRANCH, {EXPORT: GIFT_EXPORT})
    made(where, "invoice-logo", status="building", branch="feat/invoice-logo")
    cut(git, "feat/invoice-logo", {INVOICE: b"invoice with a logo\n"})
    made(where, "report-totals", status="queued")
    assert overlaps.found(git, where, OWN, ASKED) == ()


def test_a_file_the_base_changed_after_the_branch_was_cut_is_not_the_branchs(
    tmp_path: Path,
) -> None:
    git, where = world(tmp_path)
    made(where, "invoice-logo", status="building", branch="feat/invoice-logo")
    cut(git, "feat/invoice-logo", {INVOICE: b"invoice with a logo\n"})
    git.outside_commit("main", {EXPORT: GIFT_EXPORT})
    git.fetch(where.checkout)
    assert overlaps.found(git, where, OWN, ASKED) == ()


def test_a_task_whose_branch_is_not_here_is_named_with_the_reason(
    tmp_path: Path,
) -> None:
    git, where = world(tmp_path)
    made(where, OTHER, status="building", branch=OTHER_BRANCH)
    assert overlaps.found(git, where, OWN, ASKED) == (
        overlaps.Met(
            slug=OTHER,
            status="building",
            branch=OTHER_BRANCH,
            files=(),
            why="its branch is not here",
        ),
    )


@pytest.mark.parametrize("status", ["queued", "shaping"])
def test_a_task_whose_branch_was_named_at_the_open_and_not_made_yet_is_not_named(
    tmp_path: Path, status: str
) -> None:
    git, where = world(tmp_path)
    made(where, "ticket-42", status=status, branch="ENG-42-fix-invoice")
    assert overlaps.found(git, where, OWN, ASKED) == ()


def test_a_task_whose_base_origin_does_not_have_here_is_named_with_the_reason(
    tmp_path: Path,
) -> None:
    git, where = world(tmp_path)
    made(where, OTHER, status="building", branch=OTHER_BRANCH)
    cut(git, OTHER_BRANCH, {EXPORT: GIFT_EXPORT})
    (where.checkout / ".lem" / "settings.toml").write_text(
        '[branch]\nbase = "stable"\n', encoding="utf-8"
    )
    (found,) = overlaps.found(git, where, OWN, ASKED)
    assert (found.files, found.why) == ((), "its base origin/stable is not here")


def test_a_part_whose_feature_names_no_branch_is_named_with_the_reason(
    tmp_path: Path,
) -> None:
    git, where = world(tmp_path)
    made(where, "save-items", status="building")
    made(where, OTHER, status="building", branch=OTHER_BRANCH, part_of="save-items")
    cut(git, OTHER_BRANCH, {EXPORT: GIFT_EXPORT})
    (found,) = overlaps.found(git, where, OWN, ASKED)
    assert found.why == (
        "its base is not known, since its feature names no branch that reads"
    )


def test_a_part_is_never_told_of_its_own_feature(tmp_path: Path) -> None:
    git = ModelGit.init(tmp_path, dict(FILES))
    where = workspace(tmp_path)
    made(where, "save-items", status="queued", branch="feature/save-items")
    cut(git, "feature/save-items", {EXPORT: GIFT_EXPORT})
    made(where, OWN, status="building", branch=f"feat/{OWN}", part_of="save-items")
    assert overlaps.found(git, where, OWN, ASKED) == ()


def test_a_branch_only_origin_has_is_read_from_origin(tmp_path: Path) -> None:
    git, where = world(tmp_path)
    made(where, OTHER, status="open", branch=OTHER_BRANCH)
    git.outside_commit(OTHER_BRANCH, {REPORT: b"report with gifts\n"})
    git.fetch(where.checkout)
    (found,) = overlaps.found(git, where, OWN, ASKED)
    assert (found.slug, found.status) == (OTHER, "open")
    assert [shared.path for shared in found.files] == [REPORT]


@pytest.mark.parametrize(
    ("asked", "named"),
    [(("shop/",), True), (("shop",), False), (("shop/export",), False)],
)
def test_a_path_ending_in_a_slash_meets_every_path_under_it_and_no_other_does(
    tmp_path: Path, asked: tuple[str, ...], *, named: bool
) -> None:
    git, where = world(tmp_path)
    made(where, OTHER, status="building", branch=OTHER_BRANCH)
    cut(git, OTHER_BRANCH, {EXPORT: GIFT_EXPORT})
    assert bool(overlaps.found(git, where, OWN, asked)) is named


def test_the_own_task_is_never_named(tmp_path: Path) -> None:
    git, where = world(tmp_path)
    cut(git, f"feat/{OWN}", {EXPORT: GIFT_EXPORT})
    assert overlaps.found(git, where, OWN, ASKED) == ()


def test_a_call_for_a_task_that_is_not_there_is_refused(tmp_path: Path) -> None:
    git, where = world(tmp_path)
    with pytest.raises(Refusal):
        overlaps.found(git, where, "no-such-task", ASKED)
