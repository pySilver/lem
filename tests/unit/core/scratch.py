"""What the cases of the test entry share: a scratch checkout with a copy of the entry, the real
.venv and a small suite of its own, the runs of that entry as a caller's shell or a landing starts
it, and the facts of a landing's choice and last line that its unit cases build on.

A scratch checkout's full run holds a lock of its own tree, so that it never waits for the real
full run that may run these cases. A landing scratch is in git, with one case in each level and a
second case of the browser level, its origin/main at its first commit and the task's one commit
on top. Each case it holds writes its level, its xdist worker and the count of workers into the
file `ran` beside the checkout, which `ran_levels` reads."""

import os
import re
import select
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import IO

import levels
from fakes.repo import run_git
from lem.store import places

TESTS = Path(__file__).resolve().parents[2]
ROOT = TESTS.parent
ENTRY_FILES = ("__main__.py", "conftest.py", "levels.py", "gates.py")
# The machine's lock of a full run, and the lock of a scratch tree's own full run in its place,
# so that a scratch full run never waits for the real one that runs these cases.
MACHINE_LOCK = 'FULL_LOCK = Path("/tmp/lem-full-run.lock")\n'
TREE_LOCK = 'FULL_LOCK = Path(__file__).parent / "full-run.lock"\n'
# A scratch's levels hold a case or two, so the suite's budgets say nothing of them: the
# scratch's levels.py has none, so that no scratch run is over a budget, and the end of each
# level's line is its time alone, which differs on each run (`untimed`).
NO_BUDGETS = "\nBUDGETS = ()\n"
TIMED = re.compile(r", in \d+ s, no budget$")
PASSING = "def test_pass():\n    pass\n"
# The lock file of `lem serial` in a scratch checkout, which the browser level of a full run and
# the browser case files of a landing hold.
SERIAL_LOCK = Path(".lem") / "state" / "locks" / "serial.lock"
# The counts of a level with one case, which passed, as the last line of a landing gives them.
ONE = "collected 1, passed 1, skipped 0, failed 0"
FAST_RAN = ["gates", "unit", "model", "histories", "contract", "hooks"]
# The fast levels' part of the last line of a landing in which each of them passed its one case.
FAST_NAMES = ", ".join(f"{name} ({ONE})" for name in FAST_RAN)
# What the last line of every landing says of the slow levels.
AT_NIGHT = "journeys and browser run each night and before a release"
# A level with one case, which passed, as its child writes the counts.
PASSED = {
    "collected": 1,
    "passed": 1,
    "skipped": 0,
    "failed": 0,
    "uncollected": 0,
    "problems": 0,
}
# The case of criterion 6 of docs/plans/2026-12-08-landing-stops-at-its-first-red-level.md: the
# app and a fixture change, and no case file of a slow level.
CARDS = ("src/lem/board/views/cards.py", "tests/fixtures/board.py")
# The case of criterion 1: the four failed cases of a unit level, as their result lines name
# them, and the start of the last line of a landing that stopped there after gates.
FOUR_FAILED = (
    "unit.core.test_store.test_one",
    "unit.core.test_store.Races.test_two",
    "unit.landing.test_merge.test_three[a]",
    "unit.test_four",
)
UNIT_STOP = (
    "total: collected 7, passed 3, skipped 0, failed 4 (unit 4); "
    f"ran gates ({ONE}), unit (collected 6, passed 2, skipped 0, failed 4); "
    f"failed: {', '.join(FOUR_FAILED)}; "
)


def scratch(work: Path, level: str = "unit", **files: str) -> Path:
    """A checkout in `work` with a copy of the entry, whose full run holds a lock of the tree,
    the real .venv, and `files` in the folder of `level`; its folder of tests."""
    tests = work / "tests"
    (tests / level).mkdir(parents=True)
    for name in ENTRY_FILES:
        shutil.copy(TESTS / name, tests / name)
    text = (TESTS / "levels.py").read_text()
    assert text.count(MACHINE_LOCK) == 1, "levels.py names the machine's lock once"
    (tests / "levels.py").write_text(text.replace(MACHINE_LOCK, TREE_LOCK) + NO_BUDGETS)
    shutil.copy(ROOT / "pyproject.toml", work / "pyproject.toml")
    (work / ".venv").symlink_to(ROOT / ".venv")
    for name, text in files.items():
        (tests / level / f"{name}.py").write_text(text)
    return tests


def entry_env(work: Path, **caller: str) -> dict[str, str]:
    """The variables a caller's shell would hand the scratch entry."""
    env = dict(os.environ)
    env.update(
        caller,
        LEM_SERVE="on",
        PYTHONPATH=str(work),
        LEM_PLUGIN_ROOT=str(work),
        AGTERM_SESSION_ID="a-session-of-the-owner",
        CLAUDE_PLUGIN_ROOT=str(work),
        JEV_API_KEY="a-key-of-the-owner",
        OPENROUTER_API_KEY="a-key-of-the-owner",
        GIT_CONFIG_GLOBAL=str(work / "the-owners.gitconfig"),
    )
    for name in ("HOME", "XDG_CONFIG_HOME", "TMPDIR"):
        folder = work / name
        folder.mkdir(exist_ok=True)
        env[name] = env["CALLER_" + name] = str(folder)
    return env


def run_entry(
    work: Path, *args: str, **caller: str
) -> subprocess.CompletedProcess[str]:
    """Run the scratch entry with the variables a caller's shell would hand it."""
    return subprocess.run(
        [sys.executable, "-I", "-B", str(work / "tests"), *args],
        cwd=work,
        env=entry_env(work, **caller),
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


def run_merged(work: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run the scratch entry with its standard error merged into its output, as the landing
    reads a check's output."""
    return subprocess.run(
        [sys.executable, "-I", "-B", str(work / "tests"), *args],
        cwd=work,
        env=entry_env(work),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=240,
        check=False,
    )


def start_entry(work: Path, *args: str) -> subprocess.Popen[str]:
    """Start the scratch entry, its standard error in a pipe of its own."""
    return subprocess.Popen(
        [sys.executable, "-I", "-B", str(work / "tests"), *args],
        cwd=work,
        env=entry_env(work),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def assert_results(
    ran: subprocess.CompletedProcess[str], code: int, *lines: str
) -> None:
    """The exit status, the collected line, the result lines in any order (xdist's workers
    finish in theirs), then only detail lines, and the total last."""
    said = ran.stdout.splitlines()
    results = [
        line
        for line in said
        if line.startswith(("collected ", "ok ", "FAIL ", "SKIP "))
    ]
    got = (ran.returncode, results[:1], sorted(results[1:]))
    assert got == (code, list(lines[:1]), sorted(lines[1:])), ran.stdout + ran.stderr
    assert sorted(said[: len(lines)]) == sorted(lines)
    assert said[-1].startswith("total: "), said[-1]
    for detail in said[len(lines) : -1]:
        assert not detail or detail.startswith("  "), detail


def wait_for(stream: IO[str], text: str, seconds: float = 30) -> str:
    """The first line of `stream` that holds `text`, within `seconds`."""
    deadline = time.monotonic() + seconds
    while (left := deadline - time.monotonic()) > 0:
        if select.select([stream], [], [], left)[0]:
            line = stream.readline()
            if text in line:
                return line
            if not line:
                break
    raise AssertionError(f"no line with {text!r} in {seconds} s")


def recorded(level: str, count: int) -> str:
    """`count` passing cases, each of which writes its level, its xdist worker and the count of
    workers into the file `ran` beside the scratch checkout."""
    case = (
        "def test_{n}():\n"
        '    worker = os.environ.get("PYTEST_XDIST_WORKER", "main")\n'
        '    workers = os.environ.get("PYTEST_XDIST_WORKER_COUNT", "1")\n'
        '    with (Path(os.environ["CALLER_HOME"]).parent / "ran").open("a") as ran:\n'
        '        ran.write(f"{level} {{worker}} {{workers}}\\n")\n\n'
    )
    return "import os\nfrom pathlib import Path\n\n" + "".join(
        case.format(n=n, level=level) for n in range(count)
    )


def full_scratch(work: Path, files: dict[str, str], gate: str = PASSING) -> Path:
    """A scratch checkout for a full run: its gates file holds `gate`, and each of `files`,
    named by its path in the folder of tests (`unit/test_a.py`), holds its text."""
    tests = scratch(work, next(iter(files)).split("/")[0])
    (tests / "gates.py").write_text(gate)
    for name, text in files.items():
        (tests / name).parent.mkdir(exist_ok=True)
        (tests / name).write_text(text)
    return tests


def untimed(said: list[str]) -> list[str]:
    """The lines of the levels a run printed, each without its time."""
    return [TIMED.sub("", line) for line in said if line.startswith("level ")]


def ran_levels(work: Path) -> list[list[str]]:
    """The lines of the file `ran`, each split into its level, worker and count of workers."""
    ran = work / "ran"
    return (
        [line.split() for line in ran.read_text().splitlines()] if ran.exists() else []
    )


def serial_lock(work: Path) -> Path:
    """The lock file of `lem serial` in the scratch checkout `work`, in a state folder made as
    Lem makes it, with its marker, so that the entry and Lem both read the folder."""
    places.state_of(work)
    lock = work / SERIAL_LOCK
    lock.parent.mkdir()
    return lock


# A case in each level but gates, and a second case of the browser level, each writing its level
# into the file `ran`.
EACH_LEVEL = {
    **{
        f"{name}/test_{name}.py": recorded(name, 1)
        for name in (
            "unit",
            "model",
            "histories",
            "contract",
            "hooks",
            "journeys",
            "browser",
        )
    },
    "browser/test_site_page.py": recorded("site", 1),
}


def landing_scratch(
    work: Path,
    changed: dict[str, str | None],
    *,
    fetched: bool = True,
    files: dict[str, str] | None = None,
) -> Path:
    """A scratch checkout in git with a case in each level, two of the browser level, and
    `files`, whose settings name main as the base; its origin/main is its first commit when
    `fetched`, and the task's one commit writes each of `changed`, or removes it for None."""
    tests = full_scratch(
        work, {**EACH_LEVEL, **(files or {})}, gate=recorded("gates", 1)
    )
    (work / ".lem").mkdir()
    (work / ".lem" / "settings.toml").write_text('[branch]\nbase = "main"\n')
    run_git(work, "init", "--quiet")
    run_git(work, "add", "tests", ".lem")
    run_git(work, "commit", "--quiet", "-m", "the base")
    if fetched:
        run_git(work, "update-ref", "refs/remotes/origin/main", "HEAD")
    for path, text in changed.items():
        if text is None:
            run_git(work, "rm", "--quiet", path)
            continue
        (work / path).parent.mkdir(parents=True, exist_ok=True)
        (work / path).write_text(text)
        run_git(work, "add", path)
    run_git(work, "commit", "--quiet", "-m", "the task")
    return tests


def choice_of(root: Path, *paths: str) -> levels.Choice:
    """What a landing runs for a diff against origin/main that changes `paths`, each of which
    is a file of `root`, the task's checkout at its HEAD."""
    for path in paths:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).touch()
    return levels.chosen(levels.Diff("origin/main", paths), root)


def green(*names: str) -> list[levels.Ended]:
    """Each of the levels `names` ended with one case, which passed."""
    return [levels.Ended(name, 0, PASSED) for name in names]


def all_green(choice: levels.Choice) -> list[levels.Ended]:
    """Every level of `choice` ended with one case, which passed: a run that did not stop."""
    return green(*choice.names)


def unit_failed() -> levels.Ended:
    """The unit level of criterion 1's case, which failed its four cases of `FOUR_FAILED`."""
    return levels.Ended(
        "unit",
        1,
        {**PASSED, "collected": 6, "passed": 2, "failed": 4},
        cases=FOUR_FAILED,
    )
