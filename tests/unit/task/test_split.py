"""`lem task split NAME --file CRITERIA` after the owner's yes
(`docs/plans/2026-12-09-lem-proposes-the-split.md`, task 1): the lead's split of criteria he
approved with no headings gives each part his approval of its own criteria and leaves his
approval as he gave it (criterion 6), a grouping that changes a word of his is refused by its
criterion's number (criterion 7), and a feature asked as "plan only" splits at his build of the
plan of the whole and not before (criterion 3).

Each case splits in a real repository with origin, since the split cuts `feature/NAME` there."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.repo import RealRepo, run_git
from lem.app.criteria import approve, persona
from lem.app.tasks import building, listing, split, worktree
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import digest, reads
from lem.model.criteria.read import sheet_of
from lem.model.task import holds, plan_read
from lem.records.task import Shape
from lem.records.work import Plan
from lem.store import places, tasks
from unit.task.spaces import made, read
from unit.task.spaces import workspace as space

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace

FEATURE = "board-search"
BRANCH = f"feature/{FEATURE}"
SEARCH = "### search-box: the board finds a task by its words"
FILTERS = "### saved-filters: the board keeps the owner's filters and shares them"
WHOLE = "### The whole feature"
CRITERIA = (
    "A search box finds a task by a word of its ask: “invoice” finds fix-the-invoice.",
    "The search finds a word of a task's slug: “login” finds fix-the-login.",
    "An empty search shows every task: the box cleared shows all 12 tasks.",
    "A search with no match says so: “zebra” shows “No task has these words”.",
    "A filter is saved under a name: “mine” keeps the filter “by me, open”.",
    "A saved filter is in the list of filters: “mine” is in the list after a reload.",
    "A saved filter is removed from the list: “mine” is gone after its removal.",
    "A saved filter opens the board filtered: “mine” shows 3 of the 12 tasks.",
    "A share link opens the board with the same filter: “mine” shows 3 tasks there.",
)
SIZE = (
    "Size: full, because the board gets a search box, saved filters and a share link."
)


def text_of(groups: tuple[tuple[str | None, range], ...]) -> str:
    """A criteria file of CRITERIA, each range of numbers under its heading (None: none)."""
    rows = ["# Board search", "", "## Acceptance criteria", "", SIZE, ""]
    for heading, numbers in groups:
        if heading is not None:
            rows += [heading, ""]
        rows += [f"{number}. {CRITERIA[number - 1]}" for number in numbers]
        rows.append("")
    rows += [
        "## The load",
        "",
        "One owner, 12 tasks; the search answers in a second.",
        "",
    ]
    return "\n".join(rows)


FLAT = text_of(((None, range(1, 10)),))
GROUPED = text_of(((SEARCH, range(1, 5)), (FILTERS, range(5, 10))))
SHAPE = Shape(type="feat", why="a new feature", track="full", then="interview")
PLAN = "docs/plans/2026-12-09-board-search.md"
HIS_BUILD = "his build first"


def personas_read(checkout: Path, slug: str, text: str) -> None:
    """The personas' read of the criteria `text` of the task `slug`, with nobody confused."""
    sheet = sheet_of(text, "criteria.md")
    found = reads.Found(
        asked=2,
        answered=2,
        families=("opus", "sol"),
        criteria=len(sheet.criteria),
        flagged=0,
        digest=digest.of_texts(sheet.size, sheet.criteria),
    )
    persona.noted(checkout, slug, ("done", "lem"), found)


def approved(where: Workspace, text: str) -> None:
    """The feature's criteria `text`, read by the personas and approved by the owner."""
    path = where.checkout / "approved.md"
    path.write_text(text, encoding="utf-8")
    personas_read(where.checkout, FEATURE, text)
    approve.approved(where.checkout, FEATURE, approve.Asked(by="owner", path=path))


def changed(where: Workspace, change: Callable[[Record], Record]) -> Record:
    """The feature's record after `change`."""
    revision = read(where, FEATURE).revision
    return tasks.update(where.state, FEATURE, change, revision)


def building_now(found: Record) -> Record:
    """The feature moved to `building` by its lead, with no plan on record."""
    return holds.moved(found, status="building", line="the lead plans", now=clock.now())


def shaped(tmp_path: Path, text: str = FLAT) -> Workspace:
    """A real repository with origin, and the feature approved as `text` and shaping in
    it."""
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"one\n"})
    where = space(repo.checkout)
    made(where, FEATURE, ask="the board gets search", status="shaping", shape=SHAPE)
    approved(where, text)
    return where


def feature(tmp_path: Path, text: str = FLAT) -> Workspace:
    """A real repository with origin, and the feature approved as `text` and building in
    it."""
    where = shaped(tmp_path, text)
    changed(where, building_now)
    return where


def grouped_file(where: Workspace, text: str = GROUPED) -> Path:
    """The lead's file of the split."""
    path = where.checkout / "split.md"
    path.write_text(text, encoding="utf-8")
    return path


def refused(where: Workspace, path: Path) -> Refusal:
    with pytest.raises(Refusal) as error:
        split.split(where.checkout, FEATURE, path)
    return error.value


def plan_only(found: Record) -> Record:
    """The feature asked as "plan only"."""
    return replace(found, task=replace(found.task, plan_only=True))


def stopped_at_the_plan(found: Record) -> Record:
    """The feature asked as "plan only", its plan of the whole on record and held for the
    owner's read."""
    task = replace(found.task, plan=Plan(path=PLAN, tasks=11), plan_only=True)
    moved = holds.moved(
        replace(found, task=task), status="planned", line="plan", now=clock.now()
    )
    return plan_read.waiting(moved, now=clock.now(), explainer="plan-1.html")


# Criterion 6: the lead's split of a flat approval


def test_a_flat_approval_split_by_the_lead_makes_two_parts_with_his_approval(
    tmp_path: Path,
) -> None:
    where = feature(tmp_path)
    before = read(where, FEATURE).task.criteria.approvals
    handoff = places.task_folder(where.state, FEATURE) / "handoff.md"
    limit = "- Review limits: codex-only with full coverage."
    handoff.write_text(f"## Constraints\n{limit}\n\n## Next step\nSplit the feature.")
    done = split.split(where.checkout, FEATURE, grouped_file(where))
    assert [(one.slug, one.status, one.after) for one in done.parts] == [
        ("search-box", "shaping", ()),
        ("saved-filters", "queued", ("search-box",)),
    ]
    task = read(where, FEATURE).task
    assert task.criteria.approvals == before
    assert (task.status, task.after) == ("queued", ("search-box", "saved-filters"))
    his = before[-1]
    for slug, numbers in (("search-box", range(1, 5)), ("saved-filters", range(5, 10))):
        kept = read(where, slug).task.criteria
        texts = [one.text for one in kept.criteria]
        assert texts == [CRITERIA[number - 1] for number in numbers]
        [copy] = kept.approvals
        assert (copy.by, copy.at) == ("owner", his.at)
        assert [one.text for one in copy.criteria] == texts
        current = listing.shown(where.checkout, slug).feature_constraints
        assert current and current.text == limit

    # The feature can change its limits after the part opened or while it waits.
    handoff.write_text("## Constraints\nnone\n")
    current = listing.shown(where.checkout, "search-box").feature_constraints
    assert current and current.text == "none"
    handoff.write_text(f"## Settled\n~~~\n## Constraints\n{limit}\n~~~\n")
    older = listing.shown(where.checkout, "saved-filters").feature_constraints
    assert older and older.unavailable
    handoff.unlink()
    absent = listing.shown(where.checkout, "saved-filters").feature_constraints
    assert absent and absent.unavailable and absent != older


# Criterion 7: a word changed is refused, and names its criterion


def test_a_grouping_that_changes_a_word_of_criterion_9_is_refused_and_splits_nothing(
    tmp_path: Path,
) -> None:
    where = feature(tmp_path)
    text = GROUPED.replace("A share link opens", "A share link that expires opens")
    found = refused(where, grouped_file(where, text))
    assert found.code == "split-differs"
    assert "criterion 9 " in found.why
    task = read(where, FEATURE).task
    assert (task.status, task.after) == ("building", ())
    assert not places.task_folder(where.state, "search-box").exists()


# Criterion 3: a feature asked as "plan only" splits at his build, and not before


def test_a_plan_only_feature_splits_at_his_build_and_not_before(tmp_path: Path) -> None:
    text = text_of(
        ((SEARCH, range(1, 5)), (FILTERS, range(5, 9)), (WHOLE, range(9, 10)))
    )
    where = shaped(tmp_path, text)
    changed(where, plan_only)
    path = grouped_file(where, text)
    assert refused(where, path).fix.startswith(HIS_BUILD)
    changed(where, building_now)
    assert refused(where, path).fix.startswith(HIS_BUILD)
    worktree.worktree(where.checkout, FEATURE, path_only=False, asked=(BRANCH, None))
    tree = where.lem / "worktrees" / FEATURE
    (tree / "docs" / "plans").mkdir(parents=True)
    (tree / PLAN).write_text("# The plan of the whole\n", encoding="utf-8")
    run_git(tree, "add", PLAN)
    run_git(
        tree, "commit", "--quiet", "--message", "docs(plans): the plan of the whole"
    )
    changed(where, stopped_at_the_plan)
    assert refused(where, path).fix.startswith(HIS_BUILD)
    assert read(where, FEATURE).task.after == ()
    building.started(where, FEATURE)
    done = split.split(where.checkout, FEATURE, path)
    assert done.starts == ("search-box",)
    assert read(where, FEATURE).task.status == "queued"
