"""The rules of the green verdict that only real git can show, each in a throwaway repository with
Lem's git adapter bound to it: rows C010, C023 (its read of the plan at the tip; its rule is a
unit case, `tests/unit/landing/green/test_checks.py`) and X014 of the merged list of the new
suite, and criterion 4 of `docs/plans/2026-12-14-backlog-counts-only-its-folder.md`. Each case reads the keys of what the code gives (a refusal's code, the files a sweep
names, a chain of commits, a hold), never its words.

C010 holds the helpers the checks judge with (`checks_judge.tree_refusal`, `checks_tree.swept`);
the record of a refused run is the journey's
(`tests/journeys/landing/test_checks.py::test_a_command_that_changes_the_tree_it_judges_is_refused`).
"""

import datetime as dt
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, NamedTuple

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.records import record
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.addons.proposals import review_findings
from lem.app import wiring
from lem.app.landing import (
    checks_git,
    checks_judge,
    checks_plan,
    checks_run,
    checks_tree,
    frame,
    item_carry,
    merged,
)
from lem.app.tasks import where
from lem.kernel.errors import Refusal
from lem.model.criteria.read import sheet_of
from lem.model.landing import checks
from lem.model.landing.world import Held
from lem.ports.place import Place
from lem.records.landing.record import Landing
from lem.records.red import Inputs
from lem.store import tasks
from unit.criteria.world import FULL, SMALL
from unit.landing.proposals import checked, full
from unit.landing.worlds import BRANCH, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "fix-the-login"
FILES = {"README.md": b"The login.\n", "login.py": b"enabled = True\n"}
TAKEN = "taken"


def port_of(repo: RealRepo, home: Path) -> git_cli.GitCli:
    """Lem's git adapter over the repository, with the test's git environment."""
    return git_cli.bind(Place(checkout=repo.checkout, home=home, environ=git_env()))


def commit(where: Path, files: dict[str, bytes | None], message: str) -> str:
    """A commit of `files` in `where`, and its sha."""
    write(where, files)
    run_git(where, "add", "--all")
    run_git(where, "commit", "--quiet", "--message", message)
    return run_git(where, "rev-parse", "HEAD")


# C010: a check command that changes a tracked file or makes a commit earns no pass, and the
# checks remove the untracked files their commands leave. The worktree is clean before the
# command, as the checks find it: the step `start` refuses one with a file git does not know.


class TreeCase(NamedTuple):
    """A check command, and what the checks then find: the code of the tree's refusal (None
    when the tree holds), the files the sweep names, the files git then finds untracked, and
    whether the folder the command made is left."""

    command: str
    code: str | None
    gone: tuple[str, ...] = ()
    untracked: tuple[str, ...] = ()
    folder_left: bool = False


class TreeSeen(NamedTuple):
    """What the checks found after the command."""

    code: str | None
    gone: tuple[str, ...]
    untracked: tuple[str, ...]
    folder_left: bool


COMMIT = "git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x"
TREES = [
    pytest.param(
        TreeCase("echo more >> README.md", "tracked-change"), id="c010-a-tracked-file"
    ),
    pytest.param(TreeCase(COMMIT, "tracked-change"), id="c010-a-commit"),
    pytest.param(
        TreeCase(
            "mkdir -p out/deep && touch out/deep/left.txt left.txt",
            None,
            gone=("left.txt", "out/deep/left.txt"),
        ),
        id="c010-files-left",
    ),
]


def task_context(tmp_path: Path) -> frame.Context:
    """The task's clean worktree on its branch, one commit over `main`, and the context of a
    step of its landing with Lem's git adapter."""
    repo = RealRepo.init(tmp_path / "repo", FILES)
    space = workspace(repo.checkout)
    path = where.worktree(space, SLUG)
    run_git(repo.checkout, "worktree", "add", "-q", "-b", BRANCH, str(path), "main")
    commit(path, {"login.py": b"enabled = False\n"}, "fix: the login")
    stored = tasks.create(space.state, record(SLUG, branch=BRANCH))
    ports = wiring.Ports(
        git=port_of(repo, tmp_path / "home"),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    return frame.Context(ports=ports, workspace=space, record=stored, world=world())


@pytest.mark.parametrize("case", TREES)
def test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes(
    tmp_path: Path, case: TreeCase
) -> None:
    context = task_context(tmp_path)
    worktree = context.worktree
    tip = run_git(worktree, "rev-parse", "HEAD")
    before = checks_git.untracked(worktree)
    checks_run.output_of(context, case.command)
    gone = checks_tree.swept(worktree, before)
    refusal = checks_judge.tree_refusal(context, tip)
    seen = TreeSeen(
        code=refusal.code if refusal else None,
        gone=gone,
        untracked=checks_git.untracked(worktree),
        folder_left=(worktree / "out").exists(),
    )
    assert seen == TreeSeen(case.code, case.gone, case.untracked, case.folder_left)


# C023, the read: the checks take the criteria on record only when the plan at the run's tip,
# as git holds it, has the same criteria; not the plan of the worktree, nor of another commit.

PLAN = "docs/plans/2026-12-11-gift-note.md"


class PlanCase(NamedTuple):
    """Which commit the run's tip is, and what `verified` gives: `taken`, or the code of its
    refusal."""

    tip: str
    outcome: str


PLANS = [
    pytest.param(PlanCase("approved", TAKEN), id="c023-the-approved-plan-at-the-tip"),
    pytest.param(PlanCase("changed", "criteria"), id="c023-other-criteria-at-the-tip"),
    pytest.param(PlanCase("base", "criteria"), id="c023-no-plan-at-the-tip"),
]


@pytest.mark.parametrize("case", PLANS)
def test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees(
    tmp_path: Path, case: PlanCase
) -> None:
    repo = RealRepo.init(tmp_path / "repo", FILES)
    checkout = repo.checkout
    tips = {
        "base": run_git(checkout, "rev-parse", "HEAD"),
        "approved": commit(checkout, {PLAN: FULL.encode()}, "docs: the plan"),
        # the worktree's plan, at HEAD, is not the approved one: the read is the tip's
        "changed": commit(checkout, {PLAN: SMALL.encode()}, "docs: other criteria"),
    }
    made = full()
    approved = sheet_of(FULL, PurePosixPath(PLAN).name).digest
    criteria = replace(made.task.criteria, digest=approved)
    stored = replace(made, task=replace(made.task, criteria=criteria))
    found = Inputs(tip=tips[case.tip], base=tips["base"], plan=PLAN)
    try:
        given = checks_plan.verified(checkout, stored, found)
    except Refusal as refused:
        outcome = refused.code
    else:
        outcome = TAKEN if given == criteria else "other"
    assert outcome == case.outcome


# X014: a commit of the backlog items the landing filed after the checks carries their run to
# the new tip; a commit of code, or one that changes an item that was there, does not.

ITEM = "docs/backlog/the-receipt-is-not-sent.md"
OLD = "docs/backlog/an-old-item.md"


class CarryCase(NamedTuple):
    """The files of the one commit after the checked tip, and whether the checks then hold
    (with the chain of the checked tip and that commit)."""

    files: dict[str, bytes | None]
    held: bool


CARRIES = [
    pytest.param(
        CarryCase({ITEM: b"the receipt\n"}, held=True), id="x014-an-item-only-commit"
    ),
    pytest.param(
        CarryCase({"receipt.py": b"sent = True\n"}, held=False),
        id="x014-a-code-commit",
    ),
    pytest.param(
        CarryCase({OLD: b"an old item, changed\n"}, held=False),
        id="x014-an-item-that-was-there",
    ),
]


def carried(checked_tip: str, items: tuple[str, ...]) -> Record:
    """A standard-track record whose checks passed on `checked_tip`, with `items` filed after
    them."""
    return checked(full(), tip=checked_tip, items_after=items)


@pytest.mark.parametrize("case", CARRIES)
def test_only_a_commit_of_the_filed_items_carries_the_checks(
    tmp_path: Path, case: CarryCase
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {**FILES, OLD: b"an old item\n"})
    checkout = repo.checkout
    checked_tip = run_git(checkout, "rev-parse", "HEAD")
    tip = commit(checkout, case.files, "after the checks")
    stored = carried(checked_tip, (ITEM, OLD))
    landing = stored.landing
    assert landing is not None
    gathered = item_carry.gathered(
        port_of(repo, tmp_path / "home"), checkout, landing.checked, world(tip=tip)
    )
    held = isinstance(checks.holds(stored, gathered), Held)
    chain = (checked_tip, tip) if case.held else ()
    assert (gathered.item_chain, held) == (chain, case.held)


# Criterion 4 of `docs/plans/2026-12-14-backlog-counts-only-its-folder.md`: after the merge of a
# task that holds an item the owner's Keep wrote, untracked in `docs/backlog` of the main
# checkout, the landing removes that item and its copy in the state folder's backlog; an item
# git tracks there (here staged, so that the base does not hold it too), or one origin's base
# holds (here untracked in the checkout with words of its own, which a fast-forward does not
# write over), stays, and so does every other file. The two that stay land first. The second case
# holds the inputs of must-fixes 1 and 2 of the task's first review: a task that holds a tracked
# item by a name of another case, which a file system that ignores case finds, removes nothing;
# and an untracked item that no kept finding names goes, but the old file of its name in the
# state folder's backlog stays.

KEPT = "docs/backlog/proposal-retro-2026-12-14-1.md"
TRACKED = "docs/backlog/the-receipt-is-not-sent.md"
IN_BASE = "docs/backlog/the-export-is-slow.md"
# The words of the item the base holds, in the checkout, before it follows the base.
HIS = b"# The export is slow, as I wrote it\n"
OTHER_CASE = "docs/backlog/The-Receipt-Is-Not-Sent.md"
OLD = "docs/backlog/the-merge-agent-reads-the-rulings.md"


def kept_finding(state: Path, item: str) -> None:
    """The review's findings of `state` with one finding the owner kept, whose item his Keep
    wrote at `item`, as the Keep writes the finding before its item."""
    day = dt.date(2026, 12, 14)
    one = review_findings.Finding(
        name="retro of 2026-12-14 #1",
        state="kept",
        harm=3,
        why="the owner kept it",
        days={"open": day, "kept": day},
        pick="m1/a",
        item_path=item,
        title="Kept",
    )
    review_findings.write(state, review_findings.Findings(findings=(one,)))


def landed_with(
    tmp_path: Path, repo: RealRepo, base: str, slug: str, item: str
) -> frame.Context:
    """The context of `lem land merged` for the task `slug`, whose pull request the forge
    merged into origin's `base`, and which holds the backlog item `item`."""
    space = workspace(repo.checkout)
    made = record(slug, status="landing", backlog_item=item)
    stored = tasks.create(space.state, replace(made, landing=Landing(phase="merged")))
    ports = wiring.Ports(
        git=port_of(repo, tmp_path / "home"),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    return frame.Context(
        ports=ports, workspace=space, record=stored, world=world(base=base)
    )


def test_after_the_merge_only_the_kept_item_git_does_not_track_leaves(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", FILES)
    checkout = repo.checkout
    base = repo.outside_commit("main", {IN_BASE: b"# In the base\n"})
    run_git(checkout, "fetch", "--quiet", "origin")
    space = workspace(checkout)
    copies = space.state / "backlog"
    copies.mkdir(parents=True, exist_ok=True)
    write(
        checkout,
        {KEPT: b"# Kept\n", TRACKED: b"# Tracked\n", IN_BASE: HIS},
    )
    run_git(checkout, "add", "--", TRACKED)
    for item in (KEPT, TRACKED):
        (copies / PurePosixPath(item).name).write_bytes(b"# Kept\n")
    kept_finding(space.state, KEPT)
    beside = sorted(path.name for path in (checkout / "docs/backlog").iterdir())

    for slug, item in (("in-base", IN_BASE), ("tracked", TRACKED), ("kept", KEPT)):
        merged.act(landed_with(tmp_path, repo, base, slug, item))

    left = sorted(path.name for path in (checkout / "docs/backlog").iterdir())
    gone = PurePosixPath(KEPT).name
    assert left == [name for name in beside if name != gone]
    assert sorted(path.name for path in copies.iterdir()) == [
        PurePosixPath(TRACKED).name
    ]
    assert (checkout / TRACKED).read_bytes() == b"# Tracked\n"
    assert (checkout / IN_BASE).read_bytes() == HIS


def test_after_the_merge_another_spelling_and_an_old_file_of_the_name_stay(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", FILES)
    checkout = repo.checkout
    base = run_git(checkout, "rev-parse", "HEAD")
    space = workspace(checkout)
    copies = space.state / "backlog"
    copies.mkdir(parents=True, exist_ok=True)
    write(checkout, {TRACKED: b"# Tracked\n", OLD: b"# Old\n"})
    run_git(checkout, "add", "--", TRACKED)
    for item in (TRACKED, OLD):
        (copies / PurePosixPath(item).name).write_bytes(b"# Old\n")
    kept_finding(space.state, KEPT)

    for slug, item in (("other-case", OTHER_CASE), ("old", OLD)):
        merged.act(landed_with(tmp_path, repo, base, slug, item))

    left = sorted(path.name for path in (checkout / "docs/backlog").iterdir())
    assert left == [PurePosixPath(TRACKED).name]
    assert (checkout / TRACKED).read_bytes() == b"# Tracked\n"
    assert sorted(path.name for path in copies.iterdir()) == sorted(
        PurePosixPath(item).name for item in (TRACKED, OLD)
    )
