"""The check that each criterion's tests pass on the task's branch and fail on the base commit
(`lem criteria red`), and its five inputs (`lem criteria inputs`), on a real repository: a task
with its worktree and one commit on its branch, each leaf called in this process through
`lem.cli.lazy.main` with `--repo` to the test's own repository, and the stop of a run in a
process of its own.

The working directory is a temporary folder in no repository, so a call that forgot `--repo`
touches nothing.
"""

import contextlib
import json
import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from fakes.records import record
from fakes.repo import RealRepo, run_git, write
from lem.app.landing import checks_red_words
from lem.cli import lazy
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion, CriterionTest
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    import pytest

type Envelope = dict[str, Any]

SLUG = "fix-the-login"
BRANCH = f"fix/{SLUG}"
SETTINGS = """[branch]
base = "main"

[checks]
commands = ["true"]
"""
# The change on the branch, and a test that needs it.
FEATURE = {"feature.txt": b"the login works\n"}
NEEDS_FEATURE = b"test -f feature.txt\n"
# How long a step of a stopped run may take on a loaded machine, in seconds (unmeasured
# estimate: eight other builders share this Mac).
PATIENCE = 120.0
POLL = 0.1


@dataclass(frozen=True)
class Task:
    """The test's repository and the task's worktree on its branch."""

    repo: RealRepo
    worktree: Path

    @property
    def checkout(self) -> Path:
        return self.repo.checkout

    @property
    def state(self) -> Path:
        return self.checkout / ".lem" / "state"

    def lem(self, capsys: pytest.CaptureFixture[str], *argv: str) -> Envelope:
        """`lem --repo CHECKOUT ARGV` in this process: its envelope, with its exit code."""
        code = lazy.main(["--repo", str(self.checkout), *argv])
        out = capsys.readouterr().out
        return {**json.loads(out), "code": code}

    def red_worktrees(self) -> list[str]:
        """The check's worktrees that are left: as folders, and as git lists them."""
        folders = [path.name for path in self.worktree.parent.glob(f"{SLUG}.red-*")]
        listed = run_git(self.checkout, "worktree", "list", "--porcelain")
        return folders + [line for line in listed.splitlines() if ".red-" in line]


def held_by(command: str, *files: str) -> Criteria:
    """One criterion held by one test."""
    test = CriterionTest(command=command, files=files)
    criterion = Criterion(number=1, text="the login works", tests=(test,))
    return Criteria(criteria=(criterion,), digest="d")


def made(
    folder: Path,
    monkeypatch: pytest.MonkeyPatch,
    criteria: Criteria,
    branch_files: Mapping[str, bytes],
    settings: str = SETTINGS,
) -> Task:
    """A repository with Lem's settings on `main`, the task's record, and its worktree with one
    commit of `branch_files` on its branch."""
    files = {"README.md": b"The login.\n", ".lem/settings.toml": settings.encode()}
    repo = RealRepo.init(folder / "repo", files)
    tasks.create(
        repo.checkout / ".lem" / "state", record(SLUG, branch=BRANCH, criteria=criteria)
    )
    worktree = repo.checkout / ".lem" / "worktrees" / SLUG
    run_git(repo.checkout, "worktree", "add", "-q", "-b", BRANCH, str(worktree), "main")
    staged: dict[str, bytes | None] = dict(branch_files)
    write(worktree, staged)
    run_git(worktree, "add", "--all")
    run_git(worktree, "commit", "--quiet", "--message", "the change")
    monkeypatch.chdir(folder)
    return Task(repo=repo, worktree=worktree)


def test_a_test_that_passes_on_the_branch_and_fails_on_the_base_holds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # the line names a fixture the branch changed outside any folder of tests: no pattern of a
    # test's path refuses it, and the test still fails on the base for want of the change
    script = b"grep -q login fixtures/orders.txt\n" + NEEDS_FEATURE
    files = {**FEATURE, "tests/check.sh": script, "fixtures/orders.txt": b"login\n"}
    line = ("tests/check.sh", "fixtures/orders.txt")
    task = made(tmp_path, monkeypatch, held_by("sh tests/check.sh", *line), files)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 0, envelope
    run = envelope["result"]
    assert run["ok"] is True
    words = run["tests"][0]["base_output"]
    assert run["tests"] == [
        {
            "criterion": 1,
            "command": "sh tests/check.sh",
            "files": list(line),
            "on_branch": 0,
            "on_base": 1,
            "base_output": words,
            "branch_output": "red/criterion-1.1-branch.log",
        }
    ]
    # the words of each side are kept, in one file for the test and side
    assert words == "red/criterion-1.1-base.log"
    folder = task.state / "tasks" / SLUG
    assert (folder / words).read_bytes() == b""
    assert (folder / "red" / "criterion-1.1-branch.log").read_bytes() == b""
    assert run["run_without"] == ["feature.txt"]
    assert run["inputs"]["tip"] == run_git(task.worktree, "rev-parse", "HEAD")
    kept = tasks.read(task.state, SLUG).task.criteria.red
    assert kept is not None
    assert kept.ok
    assert kept.tests[0].on_base == 1
    assert task.red_worktrees() == []


def test_a_test_that_fails_on_the_branch_keeps_what_it_printed_in_the_file_its_refusal_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    script = b"echo the login form is gone\necho the trace >&2\nexit 1\n"
    files = {**FEATURE, "tests/check.sh": script}
    task = made(
        tmp_path, monkeypatch, held_by("sh tests/check.sh", "tests/check.sh"), files
    )
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 1, envelope
    why = envelope["refusal"]["why"]
    tip = run_git(task.worktree, "rev-parse", "HEAD")
    kept = task.state / "tasks" / SLUG / "red" / f"criterion-1.1-{tip[:12]}.log"
    assert why.startswith(
        f"criterion 1: `sh tests/check.sh` fails in a fresh worktree of the branch (exit 1; "
        f"what it printed is in {kept}). "
    )
    assert kept.read_text() == "the login form is gone\nthe trace\n"
    assert task.red_worktrees() == []


def test_a_test_that_holds_keeps_only_the_end_of_what_it_printed_on_the_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    script = (
        b"echo checked\necho the start of a long trace\necho the end\n" + NEEDS_FEATURE
    )
    branch_files = {**FEATURE, "tests/check.sh": script}
    task = made(
        tmp_path,
        monkeypatch,
        held_by("sh tests/check.sh", "tests/check.sh"),
        branch_files,
    )
    monkeypatch.setattr(checks_red_words, "TAIL", len(b"the end\n"))
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 0, envelope
    folder = task.state / "tasks" / SLUG
    # the end of each side's words, where it passed and where it failed
    kept = sorted((folder / "red").iterdir())
    assert [one.name for one in kept] == [
        "criterion-1.1-base.log",
        "criterion-1.1-branch.log",
    ]
    assert [one.read_bytes() for one in kept] == [b"the end\n", b"the end\n"]
    red = tasks.read(task.state, SLUG).task.criteria.red
    assert red is not None
    assert red.tests[0].base_output == "red/criterion-1.1-base.log"
    assert red.tests[0].branch_output == "red/criterion-1.1-branch.log"
    # a run again writes the same files, with its own words
    monkeypatch.setattr(checks_red_words, "TAIL", len(b"trace\nthe end\n"))
    assert task.lem(capsys, "criteria", "red", SLUG)["code"] == 0
    assert sorted((folder / "red").iterdir()) == kept
    assert [one.read_bytes() for one in kept] == [b"trace\nthe end\n"] * 2


def test_a_skipped_test_keeps_its_words_on_the_branch_and_a_run_refused_on_the_way_keeps_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # criterion 1's test prints what `said` holds at the run; criterion 2's test says that it
    # skipped on the branch and failed on the base, as a test runner would
    said = tmp_path / "said.txt"
    said.write_text("the first run\n")
    one = f'cat "{said}"\n'.encode() + NEEDS_FEATURE
    two = b"test -f feature.txt || { echo 1 failed; exit 1; }\necho 1 skipped\n"
    files = {**FEATURE, "tests/one.sh": one, "tests/two.sh": two}
    first = CriterionTest(command="sh tests/one.sh", files=("tests/one.sh",))
    second = CriterionTest(command="sh tests/two.sh", files=("tests/two.sh",))
    criteria = Criteria(
        criteria=(
            Criterion(number=1, text="the login works", tests=(first,)),
            Criterion(number=2, text="the login is fast", tests=(second,)),
        ),
        digest="d",
    )
    task = made(tmp_path, monkeypatch, criteria, files)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 0, envelope
    named = [
        (test["criterion"], test["on_branch"], test["on_base"], test["branch_output"])
        for test in envelope["result"]["tests"]
    ]
    assert named == [
        (1, 0, 1, "red/criterion-1.1-branch.log"),
        (2, 0, 1, "red/criterion-2.1-branch.log"),
    ]
    red = tasks.read(task.state, SLUG).task.criteria.red
    assert red is not None
    folder = task.state / "tasks" / SLUG
    skipped = red.tests[1]
    assert skipped.branch_output == "red/criterion-2.1-branch.log"
    assert skipped.base_output == "red/criterion-2.1-base.log"
    assert (folder / skipped.branch_output).read_text() == "1 skipped\n"
    assert (folder / skipped.base_output).read_text() == "1 failed\n"
    kept = {one.name: one.read_bytes() for one in (folder / "red").iterdir()}
    assert kept["criterion-1.1-branch.log"] == b"the first run\n"
    # a second run whose setup fails on the base: its tests ran on the branch, and it writes
    # none of their words, so the files beside the record are the first run's
    said.write_text("the second run\n")
    setup = f'{SETTINGS}setup = ["test -f feature.txt"]\n'
    (task.checkout / ".lem" / "settings.toml").write_text(setup)
    refused = task.lem(capsys, "criteria", "red", SLUG)
    assert refused["code"] == 1, refused
    assert refused["refusal"]["why"].startswith(
        "`test -f feature.txt` of checks.setup failed in a fresh worktree of the base commit"
    )
    after = {one.name: one.read_bytes() for one in (folder / "red").iterdir()}
    assert after == {**kept, "setup-base.log": b""}
    assert tasks.read(task.state, SLUG).task.criteria.red == red
    assert task.red_worktrees() == []


def test_a_test_that_passes_on_the_base_too_does_not_hold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # the line names the changed source file beside its test (criteria-wait-line-says-it-waits,
    # 2026-11-30), so the change is on the base too; README.md is named and unchanged
    files = {**FEATURE, "tests/check.sh": NEEDS_FEATURE}
    line = ("tests/check.sh", "./feature.txt", "README.md")
    task = made(tmp_path, monkeypatch, held_by("sh tests/check.sh", *line), files)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 1, envelope
    assert envelope["refusal"]["code"] == "criteria"
    assert envelope["refusal"]["why"] == (
        "criterion 1: `sh tests/check.sh` passes on the base commit too, so it does not "
        "test the change. The branch changed these files of the test lines, and they were "
        "laid over the base commit: feature.txt, tests/check.sh. A file among them that "
        "carries the change and not the test comes off its line; a test that lives in a "
        "file with the change goes into a file of its own, or the criterion says `- no "
        "test: REASON`"
    )
    kept = tasks.read(task.state, SLUG).task.criteria.red
    assert kept is not None
    assert not kept.ok
    assert kept.tests[0].problem is not None
    # laid as ./feature.txt, it is not among the files the base run lacked; the record keeps
    # the line as it is written
    assert kept.run_without == ()
    assert kept.tests[0].files == line
    assert task.red_worktrees() == []


def test_a_script_the_base_lacks_fails_there_with_its_words_kept_whatever_starts_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # each line names a valid file, its data, and not its script, which the branch adds:
    # Python and awk fail on the base with their own exit and words, which the review judges;
    # bash's 127 is a shell's "not found"
    python = f'"{sys.executable}" -I tests/run.py'
    commands = (python, "awk -f tests/run.awk", "bash tests/run.sh")
    files = {
        **FEATURE,
        "tests/data.txt": b"the login\n",
        "tests/run.py": b"import pathlib\nassert pathlib.Path('feature.txt').is_file()\n",
        "tests/run.awk": b'BEGIN { if ((getline line < "feature.txt") <= 0) exit 1 }\n',
        "tests/run.sh": NEEDS_FEATURE,
    }
    tests = tuple(
        CriterionTest(command=command, files=("tests/data.txt",))
        for command in commands
    )
    criteria = Criteria(
        criteria=(Criterion(number=1, text="the login works", tests=tests),),
        digest="d",
    )
    task = made(tmp_path, monkeypatch, criteria, files)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 1, envelope
    assert envelope["refusal"]["why"].startswith(
        "criterion 1: `bash tests/run.sh` does not start on the base commit (exit 127)"
    )
    red = tasks.read(task.state, SLUG).task.criteria.red
    assert red is not None
    folder = task.state / "tasks" / SLUG
    ran = [(one.on_branch, one.on_base, one.problem is None) for one in red.tests]
    assert ran[2] == (0, 127, False)
    for test, script in zip(red.tests, ("tests/run.py", "tests/run.awk"), strict=False):
        assert (test.on_branch, test.problem) == (0, None), test
        assert test.on_base not in {0, 126, 127}, test
        assert test.base_output is not None
        assert script in (folder / test.base_output).read_text(), test
    assert red.run_without == (
        "feature.txt",
        "tests/run.awk",
        "tests/run.py",
        "tests/run.sh",
    )


def test_a_failed_checks_setup_is_refused_with_its_exit_and_leaves_no_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    files = {**FEATURE, "tests/check.sh": NEEDS_FEATURE}
    settings = f'{SETTINGS}setup = ["exit 3"]\n'
    criteria = held_by("sh tests/check.sh", "tests/check.sh")
    task = made(tmp_path, monkeypatch, criteria, files, settings)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 1, envelope
    kept = task.state / "tasks" / SLUG / "red" / "setup-branch.log"
    assert envelope["refusal"]["why"] == (
        "`exit 3` of checks.setup failed in a fresh worktree of the branch (exit 3; what it "
        f"printed is in {kept}), so no test could run there; its worktrees are removed"
    )
    assert kept.is_file()
    assert envelope["refusal"]["fix"] == "correct that command in .lem/settings.toml"
    assert task.red_worktrees() == []
    assert tasks.read(task.state, SLUG).task.criteria.red is None


def test_a_criterion_with_neither_a_test_nor_a_reason_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    criteria = Criteria(
        criteria=(Criterion(number=1, text="the login works"),), digest="d"
    )
    task = made(tmp_path, monkeypatch, criteria, FEATURE)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 1, envelope
    assert envelope["refusal"]["why"].startswith("criterion 1 names no test")
    assert task.red_worktrees() == []


def test_a_named_file_that_is_a_folder_on_the_branch_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    files = {**FEATURE, "tests/check.sh": NEEDS_FEATURE}
    task = made(tmp_path, monkeypatch, held_by("sh tests/check.sh", "tests"), files)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 1, envelope
    assert (
        envelope["refusal"]["why"] == "criterion 1: 'tests' is a folder on the branch"
    )


def test_criteria_inputs_gives_the_five_inputs_and_refuses_as_red_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    settings = f'{SETTINGS}setup = ["true"]\nserial = ["sh tests/serial"]\n'
    criteria = held_by("sh tests/check.sh", "tests/check.sh")
    task = made(tmp_path, monkeypatch, criteria, FEATURE, settings)
    envelope = task.lem(capsys, "criteria", "inputs", SLUG)
    assert envelope["code"] == 0, envelope
    assert envelope["result"] == {
        "task": SLUG,
        "inputs": {
            "tip": run_git(task.worktree, "rev-parse", "HEAD"),
            "base": run_git(task.checkout, "rev-parse", "main"),
            "setup": ["true"],
            "serial": ["sh tests/serial"],
        },
    }
    run_git(task.checkout, "worktree", "remove", "--force", str(task.worktree))
    for verb in ("inputs", "red"):
        refused = task.lem(capsys, "criteria", verb, SLUG)
        assert refused["code"] == 1, refused
        assert (
            refused["refusal"]["why"] == f"the task has no worktree at {task.worktree}"
        )


def test_a_serial_test_runs_under_the_serial_lock_on_the_branch_and_on_the_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answers = tmp_path / "answers.txt"
    probe = tmp_path / "probe.py"
    probe.write_text(
        "import fcntl, sys\n"
        "with open(sys.argv[1], 'a+') as lock:\n"
        "    try:\n"
        "        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
        "    except BlockingIOError:\n"
        "        print('held')\n"
        "    else:\n"
        "        print('free')\n"
    )
    lock = tmp_path / "repo" / "checkout" / ".lem" / "state" / "locks" / "serial.lock"
    script = f'"{sys.executable}" -I "{probe}" "{lock}" >> "{answers}"\ntest -f feature.txt\n'
    files = {**FEATURE, "tests/serial/probe.sh": script.encode()}
    settings = f'{SETTINGS}serial = ["sh tests/serial"]\n'
    criteria = held_by("sh tests/serial/probe.sh", "tests/serial/probe.sh")
    task = made(tmp_path, monkeypatch, criteria, files, settings)
    envelope = task.lem(capsys, "criteria", "red", SLUG)
    assert envelope["code"] == 0, envelope
    assert envelope["result"]["tests"][0]["on_base"] == 1
    assert answers.read_text().split() == ["held", "held"]


def test_a_stopped_run_ends_its_tests_removes_its_worktrees_and_frees_the_serial_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pids, marker = tmp_path / "pids.txt", tmp_path / "running"
    script = (
        "trap '' TERM\n"
        "sleep 600 &\n"
        f'echo $$ $! $PPID > "{pids}"\n'
        f'touch "{marker}"\n'
        "wait\n"
    )
    files = {**FEATURE, "tests/serial/stubborn.sh": script.encode()}
    settings = f'{SETTINGS}serial = ["sh tests/serial"]\n'
    criteria = held_by("sh tests/serial/stubborn.sh", "tests/serial/stubborn.sh")
    task = made(tmp_path, monkeypatch, criteria, files, settings)
    said = tmp_path / "said.json"
    argv = [sys.executable, "-I", "-B", "-m", "lem", "--repo", str(task.checkout)]
    with said.open("wb") as output:
        proc = subprocess.Popen(
            [*argv, "criteria", "red", SLUG],
            cwd=tmp_path,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    started: list[int] = []
    try:
        waited_for(marker.exists)
        started = [int(word) for word in pids.read_text().split()]
        proc.send_signal(signal.SIGTERM)
        assert proc.wait(timeout=PATIENCE) == 1
        envelope = json.loads(said.read_text())
        assert envelope["refusal"]["why"] == (
            "the check was stopped, and its commands are ended; its worktrees are removed"
        )
        for pid in started:
            waited_for(lambda pid=pid: gone(pid))
        # each is gone, so the cleanup below must not reach a process that took its number
        started.clear()
        assert task.red_worktrees() == []
        free = subprocess.run(
            [*argv, "serial", "--", "true"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=PATIENCE,
            check=False,
        )
        assert free.returncode == 0, free.stderr
        assert "holds the lock" not in free.stderr
    finally:
        ended(proc, started)


def waited_for(done: Callable[[], bool]) -> None:
    """Wait until `done` holds; the case fails when it does not within PATIENCE."""
    deadline = time.monotonic() + PATIENCE
    while not done():
        assert time.monotonic() < deadline, "waited too long"
        time.sleep(POLL)


def gone(pid: int) -> bool:
    """Whether no process `pid` is left."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    return False


def ended(proc: subprocess.Popen[bytes], pids: list[int]) -> None:
    """End what the case started, whatever is left of it."""
    if proc.poll() is None:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(proc.pid, signal.SIGKILL)
        proc.wait()
    for pid in pids:
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGKILL)
