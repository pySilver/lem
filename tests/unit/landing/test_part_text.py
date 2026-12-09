"""A task's place among a feature's parts in the first lines of its pull request
(`docs/plans/2026-12-09-lem-proposes-the-split.md`, task 2): a part's pull request names the
feature, the branch it merges into, its place and the other parts with their status
(criterion 3), and a plan of more than seven tasks that was not split says why, from the lead's
decision on the split (criterion 6, its second sentence)."""

from typing import TYPE_CHECKING

from fakes.records import record
from lem.app.landing import pr_feature
from lem.model.landing.propose_facts import Facts
from lem.records.work import Plan
from lem.store import tasks
from unit.landing.proposals import FULL_NOTES, full, taken
from unit.landing.test_short_body import body_of
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

FEATURE = "board-search"
BRANCH = f"feature/{FEATURE}"
PARTS = ("search-box", "saved-filters", "share-link")
WHY = "its one criterion, the export of every order, needs all eleven tasks"
DOES = "**What the owner does:**"


def first_lines(text: str) -> list[str]:
    """The lines of the pull request's text before what the owner does."""
    lines = text.splitlines()
    return lines[: next(at for at, line in enumerate(lines) if line.startswith(DOES))]


def test_criterion_3_a_part_names_its_feature_its_place_and_the_other_parts(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    tasks.create(
        where.state,
        record(FEATURE, status="queued", branch=BRANCH, after=PARTS),
    )
    statuses = ("landed", "landing", "queued")
    for slug, status in zip(PARTS, statuses, strict=True):
        tasks.create(where.state, record(slug, status=status, part_of=FEATURE))
    part = tasks.read(where.state, PARTS[1]).task
    line = pr_feature.part_line(where.state, part, BRANCH)
    assert line == (
        "**Part 2 of 3 of the feature board-search**, which merges into "
        "`feature/board-search`; the other parts: search-box (landed), share-link (queued)."
    )
    made = full(part_of=FEATURE)
    shown = first_lines(body_of(made, Facts(notes=FULL_NOTES, part=line)))
    assert line in shown
    assert pr_feature.part_line(where.state, made.task, BRANCH).startswith(
        "**Part 4 of 4 of the feature board-search**"
    )
    assert pr_feature.part_line(where.state, full().task, BRANCH) == ""


def test_criterion_6_a_plan_past_seven_tasks_that_was_not_split_says_why_first() -> (
    None
):
    decided = taken(3, "the split", "one pull request", "lead", why=WHY)
    made = full(plan=Plan(path="docs/plans/p.md", tasks=11), decisions=(decided,))
    shown = first_lines(body_of(made, Facts(notes=FULL_NOTES)))
    said = (
        "**Not split.** The plan has 11 tasks, more than seven; the lead chose "
        f'"one pull request" (decision 3): {WHY}'
    )
    assert said in shown
    unsaid = full(plan=Plan(path="docs/plans/p.md", tasks=11))
    assert (
        "**Not split.** The plan has 11 tasks, more than seven, and no decision on the "
        "split is on record, so nothing says why it stays one pull request."
    ) in first_lines(body_of(unsaid, Facts(notes=FULL_NOTES)))
    seven = full(plan=Plan(path="docs/plans/p.md", tasks=7), decisions=(decided,))
    split = Facts(notes=FULL_NOTES, parts=("- search-box: no pull request, landed",))
    for quiet, facts in ((seven, Facts(notes=FULL_NOTES)), (made, split)):
        assert not any(
            line.startswith("**Not split.**")
            for line in first_lines(body_of(quiet, facts))
        )
