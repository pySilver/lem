"""A line of resumes whose first tasks the prune deleted reads its plan from its branch (task 5
of `docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, criterion 1; decision 7 of
the ladder): `gift-note-2-2` goes on from `gift-note-3`, which went on from `gift-note-2`, and
neither `gift-note` nor `gift-note-2` has a record now. The plan came with the branch under the
first slug's name (`skills/lem/stages/park.md`), so `lem task plan-file gift-note-2-2` gives the
newest plan file its branch adds against origin's base, which only git can show: a throwaway
repository with an origin."""

from datetime import timedelta
from typing import TYPE_CHECKING

from fakes.command import lem
from fakes.records import MOMENT, record
from fakes.repo import RealRepo, run_git, write
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

SETTINGS = b'[branch]\nbase = "main"\n'
HEAD = "gift-note-2-2"
BEFORE = "gift-note-3"
GONE = "gift-note-2"
BRANCH = "feat/gift-note"
PLAN = "docs/plans/2026-11-01-gift-note.md"


def test_a_line_whose_first_tasks_are_gone_reads_the_plan_its_branch_adds(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(
        tmp_path / "repo", {".lem/settings.toml": SETTINGS, "README.md": b"a shop\n"}
    )
    checkout = repo.checkout
    run_git(checkout, "checkout", "--quiet", "-b", BRANCH)
    write(checkout, {PLAN: b"# the plan of the gift note\n"})
    run_git(checkout, "add", "--all")
    run_git(checkout, "commit", "--quiet", "--message", "the plan")
    run_git(checkout, "checkout", "--quiet", "main")
    state = places.state_of(checkout)
    earlier = MOMENT - timedelta(days=1)
    tasks.create(
        state,
        record(
            BEFORE, status="dropped", resumed_from=GONE, opened=earlier, branch=BRANCH
        ),
    )
    tasks.create(
        state, record(HEAD, status="building", resumed_from=BEFORE, branch=BRANCH)
    )

    ran = lem("task", "plan-file", HEAD, cwd=checkout)

    assert ran.code == 0, ran.stdout + ran.stderr
    found = ran.result()
    assert isinstance(found, dict)
    assert found.get("found") == PLAN
