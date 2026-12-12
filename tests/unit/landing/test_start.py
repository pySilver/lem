"""`start` (`model/landing/start.py`, `begin.py`): what it refuses, by its code, and what an open
task's new round keeps of a refusal of the merge (`landing.md` E, "Relands")."""

from typing import TYPE_CHECKING, Literal

import pytest
from inline_snapshot import snapshot

from lem.kernel.errors import Refusal
from lem.model.landing import begin, start
from lem.model.landing.world import Rules
from lem.records.landing.merge import Refused
from unit.landing.worlds import (
    BRANCH,
    MOMENT,
    OPENED,
    TIP,
    task,
    world,
)

if TYPE_CHECKING:
    from lem.records.landing.start import Started
    from lem.records.record import Record

FACTS = start.Facts()


def code_of(found: object) -> str:
    """The code of a refusal; a case fails on anything else."""
    assert isinstance(found, Refusal), found
    return found.code


def started_of(
    record: Record, *, conflicting: bool = False, **fields: object
) -> Started:
    """The start `decide` gives for `record` in the world of `fields`; a refusal fails."""
    made = start.decide(record, world(**fields), FACTS, conflicting=conflicting)
    assert not isinstance(made, Refusal), made
    return made


def test_start_refuses_a_status_a_dirty_or_gone_worktree_and_another_branch() -> None:
    status = start.decide(task("building"), world(), FACTS, conflicting=False)
    assert isinstance(status, Refusal)
    assert status.code == "status"
    assert (
        status.fix
        == "lem task move fix-the-login ready, once its builder's change is committed"
    )
    merged = task("ready", **{**OPENED, "phase": "merged"})
    assert code_of(start.decide(merged, world(), FACTS, conflicting=False)) == "status"
    ended = task("ready", **{**OPENED, "phase": "ended"})
    assert code_of(start.decide(ended, world(), FACTS, conflicting=False)) == "status"
    dirty = start.decide(task("ready"), world(clean=False), FACTS, conflicting=False)
    assert isinstance(dirty, Refusal)
    assert (dirty.code, dirty.why, dirty.fix) == (
        "dirty",
        "the task's worktree has changes nobody committed",
        "the builder commits them or removes them, then this step runs again",
    )
    gone = start.decide(task("ready"), world(tip=None), FACTS, conflicting=False)
    assert code_of(gone) == "no-worktree"
    assert isinstance(gone, Refusal)
    assert f"git worktree add .lem/worktrees/fix-the-login {BRANCH}" in gone.fix
    assert gone.why == "the task has no worktree at .lem/worktrees/fix-the-login"
    assert gone.fix == (
        "in the main checkout, `git worktree prune` forgets a worktree whose folder was "
        f"removed by hand, and `git worktree add .lem/worktrees/fix-the-login {BRANCH}` "
        "puts the task's branch back in it; then this step runs again. When the work "
        "is gone with it, `lem task move fix-the-login dropped` ends the task"
    )
    off = start.decide(
        task("ready"), world(), start.Facts(on_branch=False), conflicting=False
    )
    assert code_of(off) == "off-branch"
    assert isinstance(off, Refusal)
    assert (off.why, off.fix) == snapshot(
        (
            "the task's worktree is not on its branch docs/fix-the-login, which the landing pushes and deletes after the merge",
            "`git -C .lem/worktrees/fix-the-login switch docs/fix-the-login` in the main checkout puts it back on it, then this step runs again",
        )
    )


def test_a_protected_task_branch_or_the_base_starts_no_landing() -> None:
    guarded = Rules(base="main", commands=("true",), protected=(BRANCH,))
    found = start.decide(task("ready"), world(rules=guarded), FACTS, conflicting=False)
    assert isinstance(found, Refusal)
    assert found.code == "protected"
    assert found.why.endswith("Lem pushes nothing")
    on_base = start.decide(
        task("ready"), world(branch="main"), FACTS, conflicting=False
    )
    assert code_of(on_base) == "protected"


@pytest.mark.parametrize(
    ("source", "kind", "keep"),
    [
        ("lem", "tip", False),
        ("lem", "base", True),
        ("github", "tip", True),
    ],
)
def test_a_new_round_only_clears_lems_refusal_of_the_old_tip(
    source: Literal["lem", "github"], kind: Literal["tip", "base"], *, keep: bool
) -> None:
    refused = Refused(
        tip=TIP,
        source=source,
        kind=kind,
        line="the merge waits",
        by="merger",
        at=MOMENT,
    )
    record = task("open", **OPENED, refused=refused)
    after = begin.begun(record, started_of(record, conflicting=True), world())
    assert after.landing is not None
    assert after.landing.refused == (refused if keep else None)
