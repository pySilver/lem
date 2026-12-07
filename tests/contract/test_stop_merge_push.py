"""The owner's answer "merge with the findings filed" when origin refuses the push of the items,
on real git in a throwaway repository (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`,
task 5; criterion 8, its case): a hook of origin refuses the push of the branch, so nothing
merges, no answer is kept, the stop still holds, and its hold says the push's refusal in git's
words, which the owner reads in his Inbox. Once origin takes pushes again, a second answer
writes no item twice, pushes the commit of the items that is there, and keeps the answer. The
rule's other inputs are unit cases (`tests/unit/landing/test_stop_merge.py`)."""

from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.app import wiring
from lem.app.landing import stop_answer
from lem.app.tasks import where
from lem.kernel.errors import Refusal
from lem.model.landing import review_run
from lem.ports.place import Place
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.test_review_stop import SLUG, WHY
from unit.landing.test_stop_merge import ITEMS, MESSAGE, stopped
from unit.landing.worlds import BRANCH
from unit.task.spaces import SETTINGS, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

SAID = "the branch is frozen by a rule of the team"
HOOK = f"#!/bin/sh\necho '{SAID}' >&2\nexit 1\n"


def landed(tmp_path: Path) -> tuple[RealRepo, Workspace, str]:
    """A repository whose `main` is on origin, the task's branch one commit over it in its
    worktree, and the task stopped at round 3 with that commit reviewed."""
    files = {"login.py": b"enabled = True\n", ".lem/settings.toml": SETTINGS.encode()}
    repo = RealRepo.init(tmp_path / "repo", files)
    space = workspace(repo.checkout)
    path = where.worktree(space, SLUG)
    run_git(
        repo.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(path), "main"
    )
    write(path, {"login.py": b"enabled = False\n"})
    run_git(path, "commit", "--quiet", "--all", "--message", "fix: the login")
    tip = run_git(path, "rev-parse", "HEAD")
    tasks.create(space.state, stopped(tip))
    return repo, space, tip


def ports_of(repo: RealRepo, home: Path) -> wiring.Ports:
    """Real git over the repository, and the forge over its origin."""
    place = Place(checkout=repo.checkout, home=home, environ=git_env())
    return wiring.Ports(
        git=git_cli.bind(place),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )


def test_criterion_8_a_push_origin_refuses_merges_nothing_and_the_hold_says_gits_words(
    tmp_path: Path,
) -> None:
    repo, space, tip = landed(tmp_path)
    hook = repo.origin / "hooks" / "pre-receive"
    hook.write_text(HOOK)
    hook.chmod(0o755)
    ports = ports_of(repo, tmp_path / "home")
    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, 3, "merge", ports)
    assert error.value.code == "git-refused"
    assert SAID in error.value.why
    record = tasks.read(space.state, SLUG)
    landing = record.landing or Landing()
    assert repo.head_of(BRANCH) is None
    assert landing.answers == ()
    assert review_run.stop(landing) is not None
    hold = record.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why.startswith(
        f"{WHY}; the answer merge with the findings filed was refused, and nothing merged: "
        f"git refused the push of {BRANCH}: "
    )
    assert SAID in hold.why
    worktree = where.worktree(space, SLUG)
    items = run_git(worktree, "rev-parse", "HEAD")
    assert run_git(worktree, "log", "-1", "--format=%s") == MESSAGE
    assert run_git(worktree, "rev-parse", "HEAD~1") == tip
    listed = run_git(worktree, "diff", "--name-only", tip, items).splitlines()
    assert sorted(listed) == sorted(ITEMS)

    # origin takes pushes again: the second answer pushes the commit that is there
    hook.unlink()
    stop_answer.run(space.checkout, SLUG, 3, "merge", ports)
    after = tasks.read(space.state, SLUG)
    landing = after.landing or Landing()
    assert run_git(worktree, "rev-parse", "HEAD") == items
    assert repo.head_of(BRANCH) == items
    assert [(one.round, one.answer, one.tip) for one in landing.answers] == [
        (3, "merge", items)
    ]
    assert after.task.hold is None
    assert [one.path for one in landing.filed] == list(ITEMS)
