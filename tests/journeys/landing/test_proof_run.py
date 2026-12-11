"""The two-worktree run of the criteria's tests on a real repository: row C022 of the merged list
of the new suite. `lem criteria red` (`checks_criteria.red`, with the worktrees of
`checks_red_places`) runs each test on the branch and on the base, gives each test its own exit
on each side, lays over the base only the files the test lines name, and removes its two
worktrees. The rules it reads (`checks_red.problem_of`, `precondition`, `overlaid`) are unit
cases (`tests/unit/landing/green/test_proof.py`).

`lem` runs in this process through the tree (`lem.cli.lazy.main`) with `--repo` to the test's
own repository, and the ports are Lem's git adapter bound to it (`wiring.bound` replaced). The
working directory is a temporary folder in no repository.
"""

import json
from typing import TYPE_CHECKING, NamedTuple

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.records import record
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.app import wiring
from lem.cli import lazy
from lem.ports.place import Place
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion, CriterionTest
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

SLUG = "fix-the-login"
BRANCH = f"fix/{SLUG}"
SETTINGS = b'[branch]\nbase = "main"\n\n[checks]\ncommands = ["true"]\n'
# Each test exits with a number of its own when the change is absent, and another when a file
# its line names is not there: the exits on the base say which files the run laid over it.
FIRST = b"test -f fixtures/orders.txt || exit 4\ntest -f feature.txt || exit 3\n"
SECOND = b"test -f feature.txt || exit 5\n"
BRANCH_FILES = {
    "feature.txt": b"the login works\n",
    "tests/first.sh": FIRST,
    "tests/second.sh": SECOND,
    # a fixture outside any folder of tests: its line names it, so it is laid over the base
    "fixtures/orders.txt": b"login\n",
}
TESTS = (
    CriterionTest(
        command="sh tests/first.sh", files=("tests/first.sh", "fixtures/orders.txt")
    ),
    CriterionTest(command="sh tests/second.sh", files=("tests/second.sh",)),
)


class Seen(NamedTuple):
    """What the run gave: its exit, each test's exits on the branch and on the base as its
    record keeps them, the files the branch changed that the base run lacked, and the
    worktrees of the run that are left, as folders and as git lists them."""

    code: int
    exits: tuple[tuple[int | None, int | None], ...]
    run_without: tuple[str, ...]
    left: tuple[str, ...]


def made(folder: Path, monkeypatch: pytest.MonkeyPatch) -> RealRepo:
    """A repository with Lem's settings on `main`, the task's record with one criterion held by
    the two tests, and its worktree with one commit of the change and the tests on its
    branch."""
    repo = RealRepo.init(
        folder / "repo", {"README.md": b"The login.\n", ".lem/settings.toml": SETTINGS}
    )
    checkout = repo.checkout
    criterion = Criterion(number=1, text="the login works", tests=TESTS)
    criteria = Criteria(criteria=(criterion,), digest="d")
    tasks.create(
        checkout / ".lem" / "state", record(SLUG, branch=BRANCH, criteria=criteria)
    )
    worktree = checkout / ".lem" / "worktrees" / SLUG
    run_git(checkout, "worktree", "add", "-q", "-b", BRANCH, str(worktree), "main")
    write(worktree, dict(BRANCH_FILES))
    run_git(worktree, "add", "--all")
    run_git(worktree, "commit", "--quiet", "--message", "fix: the login")
    place = Place(checkout=checkout, home=folder / "home", environ=git_env())
    ports = wiring.Ports(
        git=git_cli.bind(place),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    monkeypatch.setattr(wiring, "bound", lambda _: ports)
    monkeypatch.chdir(folder)
    return repo


def left_of(checkout: Path) -> tuple[str, ...]:
    """The run's worktrees that are left beside the task's: as folders, and as git lists
    them."""
    folders = (checkout / ".lem" / "worktrees").glob(f"{SLUG}.red-*")
    listed = run_git(checkout, "worktree", "list", "--porcelain").splitlines()
    return (
        *sorted(path.name for path in folders),
        *(line for line in listed if ".red-" in line),
    )


def test_the_proof_run_maps_each_exit_lays_only_the_named_files_and_removes_its_worktrees(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    checkout = made(tmp_path, monkeypatch).checkout
    code = lazy.main(["--repo", str(checkout), "criteria", "red", SLUG])
    envelope = json.loads(capsys.readouterr().out)
    kept = tasks.read(checkout / ".lem" / "state", SLUG).task.criteria.red
    assert kept is not None, envelope
    seen = Seen(
        code=code,
        exits=tuple((test.on_branch, test.on_base) for test in kept.tests),
        run_without=kept.run_without,
        left=left_of(checkout),
    )
    assert seen == Seen(
        code=0, exits=((0, 3), (0, 5)), run_without=("feature.txt",), left=()
    ), envelope
