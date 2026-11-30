"""The line after a run of the checks names the step due on origin's base as it is after the
run (`model/landing/checks_next.py`, `app/landing/checks_kept.py`; criterion 6 of the plan
2026-11-30-moved-base-does-not-starve-a-task): a green run on X with origin moved to Y with a
conflict says that the task goes onto Y and the checks run again, never that the review runs;
and a failure to read origin again after the run keeps the run, with a line that says so."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import checks_after, checks_kept, checks_verdict, frame
from lem.model.criteria import contract
from lem.model.landing import base, checks_next, checks_said, moved_base
from lem.model.landing.world import Due
from lem.ports.faults import Unanswered
from lem.records.journal.landing import CheckEnd
from lem.records.landing.propose import Standing
from lem.store import tasks
from unit.landing.worlds import CHECKED, MOMENT, PREPARED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.record import Record

# The commit origin's base moved to while the checks ran on `BASE`, and its tree.
MOVED = "4" * 40
MOVED_TREE = "5" * 40
MOVED_ON = world(base=MOVED, base_tree=MOVED_TREE, base_in_tip=False)
CLASH = replace(MOVED_ON, base_conflict=True)
# A task whose checks pass and whose review has not run.
UNREAD = {**PREPARED, "reviews": (), "filed": ()}
GOES = "the task goes onto it and the checks run again, nothing for you"


def verdict_of(record: Record) -> checks_verdict.Verdict:
    """A passed run of the tip, of the contract of `record`."""
    return checks_verdict.Verdict(run=CHECKED, contract=contract.mark(record.task))


def said(record: Record, seen: World) -> str:
    """The line of a passed run of `record` that ends on the world `seen`."""
    end = checks_kept.end_of(record, seen, verdict_of(record), MOMENT)
    return end.say or ""


def test_a_green_run_whose_base_moved_with_a_conflict_says_the_rebase() -> None:
    record = task(**UNREAD)
    slug = record.task.slug
    line = said(record, CLASH)
    assert line == (
        f"{slug}: the checks passed; origin's base moved to {MOVED[:9]} with a conflict: "
        f"{GOES}"
    )
    assert "the review runs" not in line


def test_a_green_run_whose_base_moved_with_no_conflict_says_the_review() -> None:
    record = task(**UNREAD)
    assert said(record, MOVED_ON) == (
        f"{record.task.slug}: the checks passed; the review runs, nothing for you"
    )


def test_a_green_run_after_which_the_filing_is_due_says_it() -> None:
    record = task(**{**PREPARED, "filed": ()})
    assert said(record, MOVED_ON) == (
        f"{record.task.slug}: the checks passed; 1 defects outside the change wait for "
        "their place, so they are filed next, nothing for you"
    )


def test_a_green_run_of_an_approval_that_stands_on_a_moved_base_says_the_run_again() -> (
    None
):
    approval = Standing(tip=CHECKED.tip, reasons_digest="d", by_act="board", at=MOMENT)
    record = task(**{**PREPARED, "standing": approval})
    assert record.landing is not None
    reason = moved_base.strict(record.landing)
    assert said(record, MOVED_ON) == (
        f"{record.task.slug}: the checks passed; origin's base moved to {MOVED[:9]}, and "
        f"{reason}: {GOES}"
    )


@pytest.mark.parametrize(
    ("due", "words"),
    [
        (Due(step="propose", why="x"), "no review is due, so it is proposed"),
        (Due(step="checks", why="the plan moved"), "they run again, as the plan moved"),
        (
            Due(step="start", why="the tip moved after the proposal: a new round"),
            "a new round starts, as the tip moved after the proposal, nothing for you",
        ),
        (Due(step="merged", why="x"), "the forge shows the pull request merged"),
        (Due(step="merge-review", why="x"), "the merge agent reads it next"),
        (Due(step="wait", why="the base is red"), "the landing waits: the base is red"),
        (Due(step="polish", why="no pass"), "the next step is `polish`: no pass"),
        (
            Due(step="base", why=f"{base.OFF}: {base.CONFLICT}"),
            f"origin's base moved to {MOVED[:9]} with a conflict: {GOES}",
        ),
        (
            Due(step="base", why=base.OFF),
            f"the branch goes onto origin's base at {MOVED[:9]}, nothing for you",
        ),
        (
            Due(step="base", why="a rebase is in progress in the worktree"),
            "the next step is `base`: a rebase is in progress in the worktree",
        ),
    ],
)
def test_each_step_after_a_passed_run_has_its_words(due: Due, words: str) -> None:
    after = checks_next.After(due=due, base=MOVED)
    line = checks_said.ended("t", "passed", after=after)
    assert line.startswith("t: the checks passed; ")
    assert words in line
    assert "?" not in line


def context_of(tmp_path: Path, git: object, seen: World) -> frame.Context:
    """A landing's context over the task of `UNREAD` in a workspace, its world `seen` at the
    run's start, with `git` and a forge that has no pull request."""
    where = workspace(tmp_path / "checkout")
    record = tasks.create(where.state, task(**UNREAD))
    ports = Mock()
    ports.git = git
    ports.forge.find_pulls.return_value = ()
    return frame.Context(
        ports=ports,
        workspace=where,
        record=record,
        world=seen,
    )


def test_the_end_of_a_passed_run_reads_origin_again(tmp_path: Path) -> None:
    git = ModelGit.init(tmp_path / "repo", {"README.md": b"# Shop\n"})
    first = git.remote["main"]
    context = context_of(tmp_path, git, world(base=first))
    moved = git.outside_commit("main", {"other.md": b"# Another task\n"})
    record = context.record
    found = checks_after.looked(context, verdict_of(record))
    assert found is not None
    assert found.base == moved
    red = checks_verdict.Verdict(run=replace(CHECKED, outcome="red"))
    assert checks_after.looked(context, red) is context.world


def test_a_failure_to_read_origin_after_a_green_run_keeps_the_run_and_says_it(
    tmp_path: Path,
) -> None:
    git = Mock()
    git.fetch.side_effect = Unanswered("git", "could not read from remote repository")
    context = context_of(tmp_path, git, world())
    record = context.record
    verdict = verdict_of(record)
    assert checks_after.looked(context, verdict) is None
    kept = checks_kept.kept(
        record, world=context.world, verdict=verdict, at=MOMENT, unread=True
    )
    assert kept.landing is not None
    assert kept.landing.checked == CHECKED
    end = kept.journal[-1]
    assert isinstance(end, CheckEnd)
    assert end.outcome == "passed"
    slug = record.task.slug
    assert end.say == (
        f"{slug}: the checks passed; the review runs, nothing for you; origin did not "
        f"read again after the run, so `lem land next {slug}` names the next step"
    )
