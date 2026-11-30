"""Where the checks ran, in the pull request's text (`model/landing/runs_said.py`,
`app/landing/runs_seen.py`): the base of the checks when origin's base moved since, a rebase
after the owner's approval and the checks that ran again, and each red run since his approval
with the commits after it, read again from the journal and git at each write of the text."""

import dataclasses
from datetime import timedelta
from typing import TYPE_CHECKING
from unittest.mock import Mock

from msgspec.structs import replace

from fakes.git import ModelGit
from fakes.records import MOMENT
from lem.app.landing import frame, pr_text, runs_seen
from lem.kernel.errors import Refusal
from lem.model.landing import propose, propose_careful, propose_notes, runs_said
from lem.model.landing.propose_facts import Facts
from lem.model.landing.propose_runs import AfterRed, Later, Runs
from lem.records.journal.landing import CheckEnd, CommandEnd
from lem.records.landing.propose import Standing
from lem.records.landing.record import Landing
from unit.landing.worlds import BASE, BASED, CHECKED, OTHER, PREPARED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.record import Record

APPROVED_AT = MOMENT + timedelta(minutes=10)
STANDING = Standing(tip="1" * 40, reasons_digest="d", by_act="a1", at=APPROVED_AT)
RED_TIP = "7" * 40
PYTEST = CommandEnd(name="pytest", passed=False, last="1 failed, 40 passed")
RUFF = CommandEnd(name="ruff check", passed=True, last="All checks passed!")


def red_end(at_minutes: int, tip: str = RED_TIP, **fields: object) -> CheckEnd:
    """A red run of the checks that ended `at_minutes` after the moment."""
    made = CheckEnd(
        at=MOMENT + timedelta(minutes=at_minutes),
        outcome="red",
        say="docs-fix-the-login: the checks are red on pytest",
        commands=(RUFF, PYTEST),
        tip=tip,
    )
    return replace(made, **fields)


def text_of(record: Record, runs: Runs) -> str:
    """The whole text of a proposal of `record`, with `runs` as the write reads them."""
    facts = Facts(notes="none\n", runs=runs)
    careful = propose_careful.why(record, facts)
    notes = propose_notes.parsed(facts.notes)
    assert not isinstance(notes, Refusal)
    proposal = propose.Proposal(
        push=False,
        proposed=propose.made(record, world(), careful),
        careful=careful,
        notes=notes,
    )
    return pr_text.body(record, proposal, facts)


# ---- criterion 7: the base of the checks ----


def test_the_text_names_the_base_its_checks_ran_on_when_origins_base_moved_since() -> (
    None
):
    record = task(**PREPARED)
    moved = text_of(record, Runs(base="main", origin=OTHER))
    line = "The checks ran on `main` at bbbbbbbbb; `main` is at 999999999 now."
    assert line in moved.splitlines()
    assert "The checks ran on" not in text_of(record, Runs(base="main", origin=BASE))
    assert "The checks ran on" not in text_of(record, Runs())


# ---- criterion 4: the rebase after his approval ----


def test_a_rebase_after_the_owners_approval_and_its_run_are_named_only_after_it() -> (
    None
):
    based = replace(BASED, base=OTHER, at=APPROVED_AT + timedelta(minutes=1))
    checked = replace(CHECKED, base=OTHER, at=APPROVED_AT + timedelta(minutes=5))
    runs = Runs(base="main", origin=OTHER)
    after = task(
        **{**PREPARED, "based": based, "checked": checked, "standing": STANDING}
    )
    line = (
        "After the owner's approval, the branch was rebased onto `main` at 999999999, "
        "and its checks ran again."
    )
    assert line in text_of(after, runs).splitlines()
    before = task(**{**PREPARED, "checked": checked, "standing": STANDING})
    assert runs_said.rebased(before, runs) is None
    unapproved = task(**{**PREPARED, "based": based, "checked": checked})
    assert runs_said.rebased(unapproved, runs) is None


# ---- criterion 5: a red run since his approval and the commits after it ----


def test_each_red_run_since_his_approval_names_its_failed_command_and_the_commits_after() -> (
    None
):
    fix = Later(sha="f" * 40, subject="fix: the login test")
    review = Later(sha="a" * 40, subject="fix: a must-fix of the review")
    record = replace(
        task(**{**PREPARED, "standing": STANDING}),
        journal=(
            red_end(5, tip="2" * 40),
            red_end(15),
            red_end(20, tip="3" * 40, outcome="passed", commands=(RUFF,)),
            red_end(25, tip="4" * 40, outcome="refused", commands=()),
        ),
    )
    runs = Runs(
        base="main",
        origin=BASE,
        after=(AfterRed(tip=RED_TIP, commits=(fix, review)), AfterRed(tip="4" * 40)),
    )
    assert runs_said.lines(record, runs) == (
        (
            "After the owner's approval, the checks were red on 777777777: `pytest` "
            "(1 failed, 40 passed) failed. The commits after the red run: fffffffff fix: "
            "the login test; aaaaaaaaa fix: a must-fix of the review."
        ),
        (
            "After the owner's approval, the checks refused the change on 444444444. Git "
            "does not know the red run's tip, so no commit after it is named."
        ),
    )
    unapproved = replace(
        record, landing=replace(task(**PREPARED).landing or Landing(), standing=None)
    )
    assert runs_said.lines(unapproved, runs) == ()


def test_a_red_run_with_nothing_after_it_says_so() -> None:
    record = replace(task(**{**PREPARED, "standing": STANDING}), journal=(red_end(15),))
    runs = Runs(base="main", origin=BASE, after=(AfterRed(tip=RED_TIP, commits=()),))
    assert runs_said.lines(record, runs)[-1].endswith(
        "No commit came after the red run."
    )


def test_the_red_run_and_the_commits_after_it_as_the_tip_holds_them_after_a_rebase(
    tmp_path: Path,
) -> None:
    # the owner approved on a moved base; the recheck on Y was red on the task's commit;
    # a builder fixed it; origin moved to Z and the branch went onto it before the next run
    git = ModelGit.init(tmp_path / "repo", {"README.md": b"# Shop\n"})
    record = task(**{**PREPARED, "standing": STANDING})
    place = workspace(tmp_path / "checkout")
    context = frame.Context(ports=Mock(), workspace=place, record=record, world=world())
    git.worktree_add(git.checkout, context.worktree, "docs/fix-the-login", "main")
    (context.worktree / "login.md").write_bytes(b"# Login\n")
    red = git.commit(context.worktree, "docs: the login", ("login.md",))
    assert isinstance(red, str)
    (context.worktree / "login.md").write_bytes(b"# The login\n")
    fix = git.commit(context.worktree, "fix: the login test", ("login.md",))
    zed = git.outside_commit("main", {"other.md": b"# Another task\n"})
    git.fetch(context.worktree)
    tip = git.rebase(context.worktree, "origin/main", reapply=False)
    assert isinstance(tip, str)
    based = replace(BASED, tip=tip, base=zed, at=APPROVED_AT + timedelta(minutes=30))
    checked = replace(
        CHECKED, tip=tip, base=zed, at=APPROVED_AT + timedelta(minutes=40)
    )
    fields = {**PREPARED, "standing": STANDING, "based": based, "checked": checked}
    record = replace(task(**fields), journal=(red_end(15, tip=red),))
    rebased_fix = git.commits(context.worktree, zed, tip)[-1]
    assert rebased_fix.sha != fix

    def written(seen: World) -> list[str]:
        ports = Mock()
        ports.git = git
        now = dataclasses.replace(context, ports=ports, record=record, world=seen)
        return text_of(record, runs_seen.gathered(now)).splitlines()

    first = written(world(tip=tip, base=zed))
    red_line = (
        f"After the owner's approval, the checks were red on {red[:9]}: `pytest` "
        f"(1 failed, 40 passed) failed. The commits after the red run: "
        f"{rebased_fix.sha[:9]} fix: the login test."
    )
    rebase_line = (
        f"After the owner's approval, the branch was rebased onto `main` at {zed[:9]}, "
        "and its checks ran again."
    )
    assert red_line in first
    assert rebase_line in first
    assert not [line for line in first if line.startswith("The checks ran on")]
    later = git.outside_commit("main", {"more.md": b"# One more task\n"})
    second = written(world(tip=tip, base=later, base_in_tip=False))
    assert red_line in second
    assert rebase_line in second
    assert (
        f"The checks ran on `main` at {zed[:9]}; `main` is at {later[:9]} now."
        in second
    )


def test_a_red_tip_that_git_does_not_know_names_no_commit(tmp_path: Path) -> None:
    git = ModelGit.init(tmp_path / "repo", {"README.md": b"# Shop\n"})
    ports = Mock()
    ports.git = git
    head = git.remote["main"]
    record = replace(task(**{**PREPARED, "standing": STANDING}), journal=(red_end(15),))
    context = frame.Context(
        ports=ports,
        workspace=workspace(tmp_path / "checkout"),
        record=record,
        world=world(tip=head, base=head),
    )
    assert runs_seen.gathered(context) == Runs(
        base="main", origin=head, after=(AfterRed(tip=RED_TIP),)
    )
