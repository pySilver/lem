"""A conflict wake cannot begin a new landing round during the review stop."""

from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import frame, start
from lem.app.tasks import where
from lem.kernel.errors import Refusal
from lem.ports.forge_facts import Pull
from lem.store import tasks
from unit.landing.test_review_stop import attempt
from unit.landing.worlds import BRANCH, OPENED, PULL, SEEN, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize("number", [2, 3])
def test_the_conflict_wake_waits_for_the_review_stop_even_before_a_hold(
    tmp_path: Path, number: int
) -> None:
    git = ModelGit.init(tmp_path, {})
    space = workspace(tmp_path)
    reviews = tuple(attempt(each, 1) for each in range(1, number + 1))
    record = task("open", **{**OPENED, "reviews": reviews})
    slug = record.task.slug
    git.worktree_add(space.checkout, where.worktree(space, slug), BRANCH, "main")
    stored = tasks.create(space.state, record)
    shown = Pull(
        number=PULL.number,
        url=PULL.url,
        title=PULL.title,
        state="open",
        head=TIP,
        head_ref=BRANCH,
        base="main",
        mergeable="conflicting",
    )
    forge = LocalForge(remote=git, pulls={PULL.number: shown})
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=stored,
        world=world(pull=SEEN),
    )
    assert start.called(context)
    if number == 3:
        with pytest.raises(Refusal) as error:
            start.conflict_round(context, None)
        assert error.value.code == "review-stop"
        assert error.value.fix == f"lem land next {slug} names the way on"
        assert tasks.read(space.state, slug) == stored
        return
    started = start.conflict_round(context, None)
    assert started.conflicting
    assert started.round == 2
    after = tasks.read(space.state, slug)
    assert after.task.status == "landing"
    assert after.landing is not None
    assert after.landing.started == started
