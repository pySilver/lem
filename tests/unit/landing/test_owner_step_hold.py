"""A refusal that only the owner puts right holds the task for his step, and his go on lifts it
(`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, criterion 4): a reviews folder that
`lem land start` cannot move, and a git of the check of the criteria that fails. The hold keeps
the task's status, and his go on is a move to that status, `lem task move SLUG STATUS --line
"go on"`, which clears it and keeps the status, as for the block of the explainer page.

The facts only git shows come from a real, empty repository: its git refuses a worktree of a
commit it does not have, as a repository in a bad state does."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.forge import LocalForge
from fakes.git import ModelGit, Worktree
from fakes.ports import fake_ports
from lem.app.landing import checks_criteria, checks_red_run, frame
from lem.app.landing import start as land_start
from lem.kernel.errors import Refusal
from lem.model.task.ending import START_OVER
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted
from lem.records.red import Inputs, RedTest
from lem.store import places, tasks
from unit.landing.worlds import BASE, BRANCH, MOMENT, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

# The form of the hold of the owner's step (the owner's O17a): the first words of its `why`.
STEP = "waits for the owner's step: "


def stepped(space: places.Workspace, slug: str, status: str) -> None:
    """The task holds for the owner's step with its `status` kept, and his go on, a move to
    that status, clears the hold and keeps the status."""
    held = tasks.read(space.state, slug)
    hold = held.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why.startswith(STEP)
    assert held.task.status == status
    ran = lem("task", "move", slug, status, "--line", "go on", cwd=space.checkout)
    assert ran.code == 0, ran
    after = tasks.read(space.state, slug)
    assert (after.task.status, after.task.hold) == (status, None)


def test_a_reviews_folder_lem_cannot_move_and_a_failed_git_of_the_check_hold_for_his_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    space = workspace(tmp_path)
    # the start over of a ready task, whose reviews folder holds two moves cut off midway
    ready = task("ready")
    again = StateNoted(
        at=MOMENT, status="ready", line=f"{START_OVER}: the owner's word"
    )
    record: Record = tasks.create(
        space.state, replace(ready, journal=(*ready.journal, again))
    )
    context = frame.Context(
        ports=fake_ports(git, LocalForge(remote=git)),
        workspace=space,
        record=record,
        world=world(),
    )
    git.worktrees[context.worktree] = Worktree(branch=BRANCH)
    for moving in (".landing-1.moving", ".landing-2.moving"):
        (context.folder / "reviews" / moving).mkdir(parents=True)
    with pytest.raises(Refusal) as refused:
        land_start.act(context, conflicting=False)
    assert refused.value.code == "review-archive"
    stepped(space, record.task.slug, "ready")
    # the check of the criteria in the landing of another task, whose git cannot make the
    # worktree of the branch's tip
    other = task("landing")
    landing = tasks.create(
        space.state, replace(other, task=replace(other.task, slug="export-notes"))
    )
    slug = landing.task.slug
    folder = places.task_folder(space.state, slug)
    run = checks_red_run.Run(
        checkout=space.checkout,
        folder=folder,
        found=Inputs(tip=TIP, base=BASE),
        tests=(RedTest(criterion=1, command="true"),),
        without=(),
        digest="",
        laid=(),
        changed=(),
        kept=(folder / "branch-output.txt",),
    )
    monkeypatch.setattr(checks_criteria, "prepared", lambda _space, _record: run)
    with pytest.raises(Refusal) as failed:
        checks_criteria.red(space, landing, MOMENT)
    assert failed.value.code == "criteria"
    stepped(space, slug, "landing")
