"""`lem land file --fixed rN.M=COMMIT` takes as the fix only a commit of the task's own made after
the review that found rN.M, also when the branch was rebased onto a newer base since that review
(`filing_fixed.after_review`, should 1 of review 1 of no-worth-no-files-are-left): a commit of the
base and the rebased copy of a commit that the review read are refused."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import filing_fixed, frame
from lem.kernel.errors import Refusal
from unit.landing.worlds import PREPARED, REVIEWED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

FIRST = {"app.py": b"enabled = True\n"}


def rebased(tmp_path: Path) -> tuple[frame.Context, dict[str, str]]:
    """A branch whose commit `own` the review read at its tip, rebased since onto the base's
    new commit `base` as `copy`, with the fix `fix` made after; the landing's context at the
    fix, and each of the four commits by its name."""
    git = ModelGit.init(tmp_path, FIRST)
    start = git.fetched["main"]
    own = git.store({**FIRST, "app.py": b"enabled = False\n"}, (start,), "fix: login")
    moved = {**FIRST, "lib.py": b"limit = 10\n"}
    base = git.store(moved, (start,), "feat: a limit")
    copy = git.store({**moved, "app.py": b"enabled = False\n"}, (base,), "fix: login")
    fix = git.store(
        {**moved, "app.py": b"enabled = None\n"}, (copy,), "fix: the defect"
    )
    made = {"own": own, "base": base, "copy": copy, "fix": fix}
    context = frame.Context(
        ports=fake_ports(git, LocalForge(remote=git)),
        workspace=workspace(tmp_path),
        record=task(**PREPARED),
        world=world(base=base, tip=fix),
    )
    return context, made


@pytest.mark.parametrize("given", ["base", "copy"])
def test_fixed_refuses_a_base_commit_or_a_rebased_copy_after_a_rebase(
    tmp_path: Path, given: str
) -> None:
    context, made = rebased(tmp_path)
    review = replace(REVIEWED, tip=made["own"])
    assert filing_fixed.after_review(context, review) == frozenset((made["fix"],))
    refused = filing_fixed.commit_of(context, review, made[given])
    assert isinstance(refused, Refusal), refused
    assert refused.code == "fixed"
