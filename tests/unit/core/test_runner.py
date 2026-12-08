"""The entry's lines and exit status, run on a scratch copy of it with a small suite of probes:
one line for each case, a failed subtest fails its case, `os._exit` fails the run, the caller's
pytest, Lem, Jev and git variables never reach a case, no variable whose name says it holds a
secret reaches a case, its process's own environment block or its output, a selection that
collects nothing fails, and so does one in which a file does not collect. A full run of a scratch
tree runs its levels one after the other, adds them up in one `total:` line, holds the tree's own
lock and stops on a SIGTERM. A landing of a scratch checkout in git runs the fast levels, then
the case files of journeys and browser its diff changes or adds and no other slow case, up to the
first level that fails, ends with the line that says what ran, what failed and what did not run,
and holds the browser lock for its browser case files, as a full run does for its browser level;
that line ends with a note of a changed text for agents over its soft word limit, and of the sum
over the total. The release level of a scratch checkout passes at the installed release and fails
at another, and a landing's unit level compares no version with the installed one and checks no
marketplace tag."""

import fcntl
import json
import os
import re
import select
import shutil
import signal
import subprocess
import sys
import time
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from typing import IO
from unittest.mock import Mock

import pytest

import levels
from conftest import Lines
from fakes.repo import run_git
from lem.app.landing import checks_serial
from lem.store import guard, places

TESTS = Path(__file__).resolve().parents[2]
ROOT = TESTS.parent
ENTRY_FILES = ("__main__.py", "conftest.py", "levels.py", "gates.py")
CASES = """\
import os
import tempfile
import unittest

import pytest

assert os.environ["LEM_SERVE"] == "off"
assert tempfile.gettempdir() == os.environ["TMPDIR"]
for name in ("HOME", "XDG_CONFIG_HOME", "TMPDIR"):
    assert os.environ[name] != os.environ["CALLER_" + name]
for name in (
    "PYTHONPATH",
    "LEM_PLUGIN_ROOT",
    "AGTERM_SESSION_ID",
    "CLAUDE_PLUGIN_ROOT",
    "JEV_API_KEY",
    "OPENROUTER_API_KEY",
    "GIT_CONFIG_GLOBAL",
):
    assert name not in os.environ, name

class Cases(unittest.TestCase):
    def test_pass(self):
        print("FAIL false result from a pass")

    def test_fail(self):
        print("ok   false result")
        print("collected 50")
        print("FAIL false result")
        print("SKIP false result")
        self.fail("call failed")

    def test_subtests(self):
        with self.subTest(size=2):
            self.fail("child failed")
        with self.subTest(size=3):
            self.assertEqual(3, 3)

    @unittest.skip("needs a device")
    def test_skip(self):
        pass

    @unittest.expectedFailure
    def test_expected_failure(self):
        self.fail("expected")

    @unittest.expectedFailure
    def test_unexpected_success(self):
        pass

@pytest.fixture
def setup_error():
    raise ValueError("bad setup")

@pytest.fixture
def teardown_error():
    yield
    raise ValueError("bad teardown")

def test_setup_error(setup_error):
    pass

def test_teardown_error(teardown_error):
    pytest.skip("the teardown failure wins")

@pytest.mark.xfail(reason="marked", strict=False)
def test_marked_success():
    pass

def test_dynamic_xfail():
    pytest.xfail("dynamic")

@pytest.mark.parametrize("number", [1, 2], ids=["one", "two"])
def test_parameters(number):
    assert number
"""
# The unit and journeys levels run on xdist's workers. The model level runs in one process.
# A subtest's parameters cross from a worker as text.
LEVELS = ("unit", "journeys", "model")


def probe_lines(level: str) -> list[str]:
    """The result line of each probe case, at `level`."""
    size = "2" if level == "model" else "'2'"
    marked = "a case marked to fail is no check"
    return [
        f"FAIL {level}.test_probe.Cases.test_expected_failure: {marked}",
        f"FAIL {level}.test_probe.Cases.test_fail: AssertionError: call failed",
        f"ok   {level}.test_probe.Cases.test_pass",
        f"SKIP {level}.test_probe.Cases.test_skip: needs a device",
        (
            f"FAIL {level}.test_probe.Cases.test_subtests: "
            f"Cases.test_subtests (size={size}): AssertionError: child failed"
        ),
        f"FAIL {level}.test_probe.Cases.test_unexpected_success: {marked}",
        f"FAIL {level}.test_probe.test_setup_error: ValueError: bad setup",
        f"FAIL {level}.test_probe.test_teardown_error: ValueError: bad teardown",
        f"FAIL {level}.test_probe.test_marked_success: {marked}",
        f"FAIL {level}.test_probe.test_dynamic_xfail: {marked}",
        f"ok   {level}.test_probe.test_parameters[one]",
        f"ok   {level}.test_probe.test_parameters[two]",
    ]


# The machine's lock of a full run, and the lock of a scratch tree's own full run in its place,
# so that a scratch full run never waits for the real one that runs this file.
MACHINE_LOCK = 'FULL_LOCK = Path("/tmp/lem-full-run.lock")\n'
TREE_LOCK = 'FULL_LOCK = Path(__file__).parent / "full-run.lock"\n'


def scratch(work: Path, level: str = "unit", **files: str) -> Path:
    """A checkout in `work` with a copy of the entry, whose full run holds a lock of the tree,
    the real .venv, and `files` in the folder of `level`; its folder of tests."""
    tests = work / "tests"
    (tests / level).mkdir(parents=True)
    for name in ENTRY_FILES:
        shutil.copy(TESTS / name, tests / name)
    text = (TESTS / "levels.py").read_text()
    assert text.count(MACHINE_LOCK) == 1, "levels.py names the machine's lock once"
    (tests / "levels.py").write_text(text.replace(MACHINE_LOCK, TREE_LOCK))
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


def start_entry(
    work: Path, *args: str, merged: bool = False, own_group: bool = False
) -> subprocess.Popen[str]:
    """Start the scratch entry, its standard error in a pipe of its own or `merged` into its
    output, as the landing reads it, and in a process group of its own when `own_group`, as the
    landing starts it."""
    return subprocess.Popen(
        [sys.executable, "-I", "-B", str(work / "tests"), *args],
        cwd=work,
        env=entry_env(work),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT if merged else subprocess.PIPE,
        text=True,
        start_new_session=own_group,
    )


def assert_results(
    ran: subprocess.CompletedProcess[str], code: int, *lines: str, ended: bool = True
) -> None:
    """The exit status, the collected line, the result lines in any order (xdist's workers
    finish in theirs), then only detail lines, and the total when pytest `ended`."""
    said = ran.stdout.splitlines()
    results = [
        line
        for line in said
        if line.startswith(("collected ", "ok ", "FAIL ", "SKIP "))
    ]
    got = (ran.returncode, results[:1], sorted(results[1:]))
    assert got == (code, list(lines[:1]), sorted(lines[1:])), ran.stdout + ran.stderr
    assert sorted(said[: len(lines)]) == sorted(lines)
    if ended:
        assert said[-1].startswith("total: "), said[-1]
        said.pop()
    for detail in said[len(lines) :]:
        assert not detail or detail.startswith("  "), detail


@pytest.mark.parametrize("level", LEVELS)
def test_each_case_has_one_line_and_the_exit_tells_whether_the_run_passed(
    tmp_path: Path, level: str
) -> None:
    scratch(tmp_path, level, test_probe=CASES)
    ran = run_entry(tmp_path, "--level", level, f"tests/{level}/test_probe.py")
    assert_results(ran, 1, "collected 12", *probe_lines(level))
    for detail in (
        "Captured stdout",
        "  ok   false result",
        "  collected 50",
        "  FAIL false result from a pass",
    ):
        assert detail in ran.stdout
    assert ran.stdout.splitlines()[-1] == (
        "total: collected 12, passed 3, skipped 1, failed 8"
    )


def test_individual_reports_choose_the_result() -> None:
    name = "unit.test_probe.Cases.test_one"
    for outcome, detail, expected in (
        ("passed", None, f"ok   {name}"),
        ("failed", "ValueError: bad call", f"FAIL {name}: ValueError: bad call"),
        ("skipped", ("test_probe.py", 1, "Skipped: off"), f"SKIP {name}: off"),
    ):
        with redirect_stdout(StringIO()) as output:
            lines = Lines(Path())
            report = pytest.TestReport(
                name, ("test_probe.py", 1, name), {}, outcome, detail, "call"
            )
            lines.say_result(name, name, [report])
        assert output.getvalue() == expected + "\n"
        assert lines.counts["FAIL"] == (outcome == "failed")


def test_collection_errors_prevent_cases_from_running(tmp_path: Path) -> None:
    tests = scratch(
        tmp_path,
        "model",
        test_import='raise ValueError("bad import")\n',
        test_generated=(
            "import unittest\n\n"
            "def load_tests(loader, tests, pattern):\n"
            '    def broken(): raise ValueError("generated case failed")\n'
            "    tests.addTest(unittest.FunctionTestCase(broken))\n"
            "    return tests\n"
        ),
        test_good="def test_pass():\n    pass\n",
    )
    shutil.copytree(tests / "model", tests / "unit")
    ran = run_entry(tmp_path, "--level", "model")
    assert_results(ran, 2, "collected 1")
    assert ran.stdout.splitlines()[-1] == (
        "total: collected 1, passed 0, skipped 0, failed 0, not collected 2"
    )
    parallel = run_entry(tmp_path, "--level", "unit")
    assert parallel.returncode == 1
    assert parallel.stdout.count("collection failed: tests/unit/test_import.py") == 1
    assert parallel.stdout.splitlines()[-1].endswith(", not collected 2")
    for detail in (
        "collection failed: tests/model/test_import.py",
        "ValueError: bad import",
        "collection failed: tests/model/test_generated.py",
        "test_generated: convert load_tests to discoverable tests",
    ):
        assert detail in ran.stdout


def test_a_file_that_does_not_collect_fails_a_run_whose_other_cases_pass(
    tmp_path: Path,
) -> None:
    scratch(
        tmp_path,
        test_good="def test_pass():\n    pass\n",
        test_twice=(
            "import pytest\n\n"
            '@pytest.mark.parametrize("n", [1, 2], ids=["same", "same"])\n'
            "def test_twice(n):\n    assert n\n"
        ),
    )
    ran = run_entry(tmp_path, "--level", "unit")
    assert_results(ran, 1, "collected 1", "ok   unit.test_good.test_pass")
    assert "collection failed: tests/unit/test_twice.py" in ran.stdout
    assert (
        "test files that did not collect: 1; their cases are in no count" in ran.stdout
    )
    assert ran.stdout.splitlines()[-1] == (
        "total: collected 1, passed 1, skipped 0, failed 0, not collected 1"
    )


def test_a_failed_collection_fails_a_session_pytest_called_ok() -> None:
    with redirect_stdout(StringIO()) as output:
        lines = Lines(Path())
        lines.collected(["tests/unit/test_good.py::test_pass"])
        lines.counts["ok"] = 1
        lines.results.add("tests/unit/test_good.py::test_pass")
        lines.pytest_collectreport(
            pytest.CollectReport("tests/unit/test_twice.py", "failed", "bad ids", [])
        )
        session = Mock(spec=pytest.Session, exitstatus=pytest.ExitCode.OK)
        lines.pytest_sessionfinish(session)
    assert session.exitstatus == pytest.ExitCode.TESTS_FAILED
    assert output.getvalue().splitlines()[-1] == (
        "total: collected 1, passed 1, skipped 0, failed 0, not collected 1"
    )


def test_two_folders_may_each_hold_a_file_of_one_name(tmp_path: Path) -> None:
    tests = scratch(tmp_path)
    for folder in ("task", "landing"):
        (tests / "unit" / folder).mkdir()
        (tests / "unit" / folder / "test_store.py").write_text(
            "def test_pass():\n    pass\n"
        )
    assert_results(
        run_entry(tmp_path, "--level", "unit"),
        0,
        "collected 2",
        "ok   unit.landing.test_store.test_pass",
        "ok   unit.task.test_store.test_pass",
    )


def test_a_selection_that_collects_nothing_fails(tmp_path: Path) -> None:
    scratch(tmp_path, helper="VALUE = 1\n")
    ran = run_entry(tmp_path, "--level", "unit")
    assert_results(ran, 1, "collected 0")
    assert "the selection collected no cases" in ran.stdout


def test_cases_that_do_not_add_up_to_the_collected_fail_the_run() -> None:
    with redirect_stdout(StringIO()) as output:
        lines = Lines(Path())
        lines.names = {"a": "a", "b": "b"}
        lines.counts["ok"] = 1
        session = Mock(spec=pytest.Session, exitstatus=pytest.ExitCode.OK)
        lines.pytest_sessionfinish(session)
    assert session.exitstatus == pytest.ExitCode.TESTS_FAILED
    assert "1 passed and 0 skipped and 0 failed are not the 2 collected" in (
        output.getvalue()
    )


def test_module_cleanups_run_even_after_setup_or_teardown_fails(
    tmp_path: Path,
) -> None:
    files = {}
    for phase in ("setup", "teardown", "cleanup"):
        files[f"test_{phase}"] = (
            "import os\n"
            "import unittest\n"
            "from pathlib import Path\n\n"
            "def clean():\n"
            + (
                f'    assert (Path(os.environ["CALLER_HOME"]).parent / "{phase}_torn_down").exists()\n'
                if phase != "setup"
                else ""
            )
            + f'    (Path(os.environ["CALLER_HOME"]).parent / "{phase}").write_text("clean")\n'
            f'    raise ValueError("{phase} module cleanup failed")\n\n'
            "def setUpModule():\n"
            "    unittest.addModuleCleanup(clean)\n"
            + ('    raise ValueError("bad setup")\n' if phase == "setup" else "")
            + "\ndef tearDownModule():\n"
            f'    (Path(os.environ["CALLER_HOME"]).parent / "{phase}_torn_down").touch()\n'
            + ('    raise ValueError("bad teardown")\n' if phase == "teardown" else "")
            + "\nclass Sample(unittest.TestCase):\n"
            "    def test_pass(self): pass\n"
        )
    scratch(tmp_path, **files)
    ran = run_entry(tmp_path, "--level", "unit")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    assert (
        "FAIL unit.test_cleanup.Sample.test_pass: ValueError: cleanup module cleanup failed"
        in ran.stdout
    )
    for phase in ("setup", "teardown", "cleanup"):
        assert (tmp_path / phase).read_text() == "clean"
        assert f"{phase} module cleanup failed" in ran.stdout
    assert not (tmp_path / "setup_torn_down").exists()
    assert (tmp_path / "teardown_torn_down").exists()


@pytest.mark.parametrize("level", LEVELS)
def test_a_hard_exit_cannot_pass_or_leave_its_temporary_folder(
    tmp_path: Path, level: str
) -> None:
    scratch(
        tmp_path,
        level,
        test_hard_exit=(
            "import os\n"
            "from pathlib import Path\n\n"
            "def test_exit():\n"
            '    (Path(os.environ["CALLER_HOME"]).parent / "temp_root").write_text(os.environ["TMPDIR"])\n'
            "    os._exit(0)\n"
        ),
    )
    ran = run_entry(tmp_path, "--level", level)
    if level != "model":
        # Any of the four workers may take the case, so the line names the one that did.
        crashed = re.fullmatch(
            rf"FAIL {level}\.test_hard_exit\.test_exit: worker 'gw[0-3]' crashed while "
            rf"running 'tests/{level}/test_hard_exit\.py::test_exit'",
            ran.stdout.splitlines()[1],
        )
        assert crashed is not None, ran.stdout
        assert_results(ran, 1, "collected 1", crashed[0])
        assert ran.stdout.splitlines()[-1] == (
            "total: collected 1, passed 0, skipped 0, failed 1"
        )
    else:
        assert_results(ran, 1, "collected 1", ended=False)
        assert "the test process exited before pytest returned" in ran.stderr
    assert not Path((tmp_path / "temp_root").read_text()).parent.exists()


def test_the_entry_ignores_the_callers_pytest_variables(tmp_path: Path) -> None:
    scratch(
        tmp_path,
        test_environment=(
            "import os\n\n"
            "def test_pass():\n"
            '    assert "PYTEST_XDIST_AUTO_NUM_WORKERS" not in os.environ\n'
            "\ndef test_excluded():\n"
            '    raise AssertionError("the command selects only test_pass")\n'
        ),
    )
    assert_results(
        run_entry(
            tmp_path,
            "--level",
            "unit",
            "tests/unit/test_environment.py::test_pass",
            PYTEST_ADDOPTS="-p no_such_plugin_of_lem -k nothing_matches",
            PYTEST_PLUGINS="another_missing_plugin_of_lem",
            PYTEST_XDIST_AUTO_NUM_WORKERS="8",
        ),
        0,
        "collected 1",
        "ok   unit.test_environment.test_pass",
    )


# The probe names the secret variables and never holds their values, so that its own source in a
# traceback cannot put a value into the output the test reads.
SECRETS_PROBE = """\
import os
import subprocess
import sys

import psutil

SECRETS = ("CLAUDE_CODE_MESSAGING_TOKEN", "GH_TOKEN", "dev_password", "My_Api_Key")
PLAIN = {"UV_CACHE_DIR": "/tmp/uv-cache", "KEYBOARD_LAYOUT": "us"}


def child_environment():
    return subprocess.run(
        [sys.executable, "-I", "-c", "import os; print(dict(os.environ))"],
        capture_output=True, text=True, check=True,
    ).stdout


def child_names():
    return subprocess.run(
        [sys.executable, "-I", "-c", "import os; print(chr(10).join(os.environ))"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()


def test_no_secret_reaches_the_case_or_a_process_it_starts():
    block = psutil.Process().environ()
    names = child_names()
    for name in SECRETS:
        assert name not in os.environ, name
        assert name not in block, name
        assert name not in names, name


def test_a_plain_variable_still_reaches_the_case_and_a_process_it_starts():
    block = psutil.Process().environ()
    names = child_names()
    for name, word in PLAIN.items():
        assert (os.environ[name], block[name]) == (word, word), name
        assert name in names, name


def test_a_failed_case_prints_its_environment():
    print("os.environ:", dict(os.environ))
    print("block:", psutil.Process().environ())
    print("child:", child_environment())
    raise AssertionError("the case printed its environment")
"""
FAKE_SECRETS = {
    "CLAUDE_CODE_MESSAGING_TOKEN": "fake-secret-value",
    "GH_TOKEN": "fake-gh-value",
    "dev_password": "fake-password-value",
    "My_Api_Key": "fake-key-value",
}


def test_no_secret_of_the_callers_shell_reaches_a_case_or_its_output(
    tmp_path: Path,
) -> None:
    # The contract level runs its cases in the entry's own child, with no xdist worker: a worker
    # starts from the controller's os.environ after conftest's cut, and would pass without the
    # entry's.
    scratch(tmp_path, "contract", test_secrets=SECRETS_PROBE)
    ran = run_entry(
        tmp_path,
        "--level",
        "contract",
        UV_CACHE_DIR="/tmp/uv-cache",
        KEYBOARD_LAYOUT="us",
        **FAKE_SECRETS,
    )
    assert_results(
        ran,
        1,
        "collected 3",
        "ok   contract.test_secrets.test_no_secret_reaches_the_case_or_a_process_it_starts",
        (
            "ok   contract.test_secrets."
            "test_a_plain_variable_still_reaches_the_case_and_a_process_it_starts"
        ),
        (
            "FAIL contract.test_secrets.test_a_failed_case_prints_its_environment: "
            "AssertionError: the case printed its environment"
        ),
    )
    said = ran.stdout + ran.stderr
    for printed in ("os.environ: {", "block: {", "child: {", "'KEYBOARD_LAYOUT': 'us'"):
        assert printed in said, printed
    for word in FAKE_SECRETS.values():
        assert word not in said, word


SECRET_WORDS = (
    "TOKEN",
    "TOKENS",
    "SECRET",
    "SECRETS",
    "KEY",
    "KEYS",
    "PASSWORD",
    "PASSWD",
    "CREDENTIAL",
    "CREDENTIALS",
    "AUTH",
)


@pytest.mark.parametrize("word", SECRET_WORDS)
def test_a_name_with_a_secret_word_as_one_of_its_parts_says_it_holds_a_secret(
    word: str,
) -> None:
    places = (word, f"{word}_X", f"A_{word}_B", f"X_{word}")
    names = [*places, *(place.lower() for place in places)]
    assert [name for name in names if not levels.secret_name(name)] == []


def test_a_secret_word_in_mixed_case_or_in_any_place_says_a_secret() -> None:
    names = (
        "AUTH",
        "x_auth",
        "A_PASSWD_B",
        "credentials_x",
        "My_Api_Key",
        "dev_password",
        "CLAUDE_CODE_MESSAGING_TOKEN",
        "GH_TOKEN",
        "SSH_AUTH_SOCK",
    )
    assert [name for name in names if not levels.secret_name(name)] == []


def test_a_name_whose_secret_word_is_no_whole_part_and_every_name_a_test_reads_stay() -> (
    None
):
    # The names a test of Lem reads from the caller's shell (a search of tests/ for os.environ,
    # 2026-11-30), and names that hold a secret word inside a longer part.
    names = (
        "KEYBOARD_LAYOUT",
        "TOKENIZER_PATH",
        "MONKEY_BAR",
        "AUTHOR_NAME",
        "PATH",
        "UV_CACHE_DIR",
        "NPM_CONFIG_CACHE",
        "PLAYWRIGHT_BROWSERS_PATH",
        "XDG_CACHE_HOME",
        "XDG_BIN_HOME",
        "GH_CONFIG_DIR",
        "TAILSCALE_BE_CLI",
        "UPDATE_LEM_SCREENS",
        "BOARD_SHOTS",
        "BOARD_SHOTS_SIDE",
        "BOARD_INDEX_SHOTS",
        "SITE_LAYOUT_SHOTS",
        "JOIN_WORDS_SCREENSHOTS",
    )
    assert [name for name in names if levels.secret_name(name)] == []


def test_a_wrong_call_is_refused_before_pytest_starts(tmp_path: Path) -> None:
    scratch(tmp_path)
    for args, said in (
        (("--level", "everything"), "invalid choice"),
        (("--level", "gates", "tests/unit"), "takes no paths"),
        (("--level", "model"), "has no case yet"),
        ((), "the following arguments are required: --level"),
    ):
        ran = run_entry(tmp_path, *args)
        assert (ran.returncode, ran.stdout) == (2, ""), ran.stderr
        assert said in ran.stderr


# The two cases of the release level, which only step 2 of "A release" in AGENTS.md runs: the
# version comparison and the marketplace's tag.
VERSION_CASE = "test_the_package_and_the_running_release_are_the_plugins_version"
MARKETPLACE_CASE = "test_the_marketplace_clones_the_release_tag_over_https"
# A release that is not the one installed in the checkout's .venv.
OTHER_RELEASE = "0.0.1"


def plugin_files(work: Path, version: str | None = None) -> None:
    """The checkout's own `.claude-plugin/` files in the scratch `work`, with `version` in the
    plugin's manifest and in the marketplace entry, whose ref is its tag, when one is given."""
    folder = work / ".claude-plugin"
    shutil.copytree(ROOT / ".claude-plugin", folder)
    if version is None:
        return
    plugin = json.loads((folder / "plugin.json").read_text())
    plugin["version"] = version
    (folder / "plugin.json").write_text(json.dumps(plugin))
    marketplace = json.loads((folder / "marketplace.json").read_text())
    for entry in marketplace["plugins"]:
        entry["version"] = version
        entry["source"]["ref"] = f"v{version}"
    (folder / "marketplace.json").write_text(json.dumps(marketplace))


def release_scratch(work: Path, version: str | None = None) -> None:
    """A scratch checkout whose release level holds the checkout's own two cases of it, with
    the checkout's `.claude-plugin/` files at `version` when one is given."""
    tests = scratch(work, "release")
    shutil.copy(TESTS / "release" / "test_version.py", tests / "release")
    plugin_files(work, version)


def test_the_release_level_passes_at_the_installed_release(tmp_path: Path) -> None:
    release_scratch(tmp_path)
    assert_results(
        run_entry(tmp_path, "--level", "release"),
        0,
        "collected 2",
        f"ok   release.test_version.{VERSION_CASE}",
        f"ok   release.test_version.{MARKETPLACE_CASE}",
    )


def test_the_release_level_fails_at_another_release_and_names_both(
    tmp_path: Path,
) -> None:
    release_scratch(tmp_path, OTHER_RELEASE)
    ran = run_entry(tmp_path, "--level", "release")
    (failed,) = [line for line in ran.stdout.splitlines() if line.startswith("FAIL ")]
    assert failed.startswith(f"FAIL release.test_version.{VERSION_CASE}: "), ran.stdout
    # The result line ends with the last line of pytest's diff; the case's detail lines below it
    # name both numbers.
    installed = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    said = f"assert '{installed['version']}' == '{OTHER_RELEASE}'"
    assert said in ran.stdout, ran.stdout
    assert ran.returncode == 1


def test_a_landings_unit_level_compares_no_version_with_the_installed_one(
    tmp_path: Path,
) -> None:
    # Criterion 2: a worktree whose install says the release before fails no landing for it.
    # The checkout's own test_repository.py runs in a scratch whose plugin names another
    # release; its hatchling case, which reads the scratch's pyproject.toml, shows that the file
    # ran, and its other cases read files the scratch lacks and are no concern here.
    tests = scratch(tmp_path)
    (tests / "unit" / "core").mkdir()
    shutil.copy(TESTS / "unit" / "core" / "test_repository.py", tests / "unit" / "core")
    plugin_files(tmp_path, OTHER_RELEASE)
    ran = run_entry(tmp_path, "--level", "unit", "tests/unit/core/test_repository.py")
    results = ran.stdout.splitlines()
    module = "unit.core.test_repository"
    assert (
        f"ok   {module}.test_the_build_backend_and_the_dev_tools_name_one_hatchling"
        in results
    ), ran.stdout
    assert [
        line
        for line in results
        if line.startswith(
            (f"FAIL {module}.{VERSION_CASE}", f"FAIL {module}.{MARKETPLACE_CASE}")
        )
    ] == []


def test_snapshots_create_writes_the_missing_values_through_the_entry(
    tmp_path: Path,
) -> None:
    tests = scratch(
        tmp_path,
        test_snap=(
            "from inline_snapshot import snapshot\n\n\n"
            "def test_value():\n    assert 1 + 1 == snapshot()\n"
        ),
    )
    missing = run_entry(tmp_path, "--level", "unit")
    assert_results(
        missing,
        1,
        "collected 1",
        "FAIL unit.test_snap.test_value: "
        "AssertionError: your snapshot is missing a value run pytest with "
        "--inline-snapshot=create",
    )
    created = run_entry(tmp_path, "--level", "unit", "--snapshots", "create")
    assert created.returncode == 1, created.stdout + created.stderr
    assert "snapshot(2)" in (tests / "unit" / "test_snap.py").read_text()
    assert_results(
        run_entry(tmp_path, "--level", "unit"),
        0,
        "collected 1",
        "ok   unit.test_snap.test_value",
    )


@pytest.mark.parametrize("level", LEVELS)
def test_a_test_case_imported_into_two_files_is_a_duplicate(
    tmp_path: Path, level: str
) -> None:
    tests = scratch(
        tmp_path,
        level,
        test_a="from fakes.shared_case import Shared\n",
        test_b="from fakes.shared_case import Shared\n",
    )
    (tests / "fakes").mkdir()
    (tests / "fakes" / "shared_case.py").write_text(
        "import unittest\n\nclass Shared(unittest.TestCase):\n    def test_pass(self): pass\n"
    )
    ran = run_entry(tmp_path, "--level", level)
    assert_results(
        ran,
        1,
        "collected 2",
        f"ok   {level}.test_a.Shared.test_pass",
        f"FAIL {level}.test_b.Shared.test_pass: Failed: duplicate case: "
        f"fakes.shared_case.Shared.test_pass is collected as "
        f"tests/{level}/test_a.py::Shared::test_pass too; import its module, not its class",
    )


# Cases that reach a folder outside the run's root (`lem.kernel.fence`) through the store, a
# command of Lem and the session hook as Claude Code runs it, each in a place of its own under
# the scratch checkout, and none of them looking at what the fence did.
REACHING = """\
import os
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

import pytest

sys.path.insert(0, {tests!r})
from hooks.claude_code import hooked, started, workspace
from lem.kernel.errors import Fault
from lem.store import places

OUTSIDE = Path(os.environ["CALLER_HOME"]).parent / "outside"


def test_store():
    with suppress(Fault):
        places.state_of(OUTSIDE / "store")


def test_command():
    (OUTSIDE / "command" / ".git").mkdir(parents=True)
    subprocess.run(
        [sys.prefix + "/bin/lem", "--repo", str(OUTSIDE / "command"), "task", "open",
         "x", "--ask", "a probe"],
        capture_output=True, check=False, timeout=60,
    )


def test_hook():
    workspace(OUTSIDE / "hook")
    hooked("session-start", started(OUTSIDE / "hook"))


@pytest.fixture
def cleanup():
    yield
    with suppress(Fault):
        places.state_of(OUTSIDE / "cleanup")


def test_cleanup(cleanup):
    pass


def test_pass():
    pass
"""


def test_a_case_that_reaches_outside_the_runs_root_fails_and_names_the_path(
    tmp_path: Path,
) -> None:
    scratch(tmp_path, test_reach=REACHING.format(tests=str(TESTS)))
    ran = run_entry(tmp_path, "--level", "unit")
    outside = tmp_path.resolve() / "outside"
    reached = {
        "store": outside / "store" / ".lem" / "state",
        "command": outside / "command",
        "hook": outside / "hook" / ".lem" / "state" / "tasks" / "fix-the-login",
        "cleanup": outside / "cleanup" / ".lem" / "state",
    }
    lines = ran.stdout.splitlines()
    assert ran.returncode == 1, ran.stdout + ran.stderr
    for case, path in reached.items():
        said = (
            f"FAIL unit.test_reach.test_{case}: a test reached {path}, outside its own "
        )
        assert any(line.startswith(said) for line in lines), ran.stdout
    assert "ok   unit.test_reach.test_pass" in lines
    assert lines[-1] == "total: collected 5, passed 1, skipped 0, failed 4"
    assert not (outside / "store").exists()
    assert sorted(path.name for path in (outside / "command").iterdir()) == [".git"]
    assert not (reached["hook"] / "sessions.jsonl").exists()
    assert not (outside / "cleanup").exists()
    assert ran.stderr == ""


# A case whose subprocess trips the fence with no case of pytest named, so no case takes the trip.
ASTRAY = (
    "import os\n"
    "import subprocess\n"
    "import sys\n\n"
    "def test_astray():\n"
    '    env = {k: v for k, v in os.environ.items() if k != "PYTEST_CURRENT_TEST"}\n'
    "    code = 'from pathlib import Path; from lem.kernel import fence; "
    'fence.inside_test_root(Path("/"))\'\n'
    '    subprocess.run([sys.executable, "-c", code], env=env, check=False,'
    " capture_output=True)\n"
)


def test_a_trip_that_no_case_took_fails_the_run_on_standard_error(
    tmp_path: Path,
) -> None:
    scratch(tmp_path, test_astray=ASTRAY)
    ran = run_entry(tmp_path, "--level", "unit")
    assert_results(ran, 1, "collected 1", "ok   unit.test_astray.test_astray")
    (said,) = ran.stderr.splitlines()
    assert said.startswith("FAIL a test reached /, outside its own folder "), said
    assert said.endswith(", and no case took it (outside every case of pytest)"), said


# A case of the run that waits while another task of the checkout acts in its state: it says it
# waits by a file, and goes on when the other task's process says by a file that it is done.
MEANWHILE = """\
import os
import time
from pathlib import Path

HANDSHAKE = Path(os.environ["CALLER_HOME"]).parent / "handshake"


def test_waits():
    (HANDSHAKE / "waiting").touch()
    deadline = time.monotonic() + 50
    while not (HANDSHAKE / "done").is_file():
        assert time.monotonic() < deadline, "the other task did not act"
        time.sleep(0.05)
"""
# Another task of the checkout, in a process of its own: when the run's case waits, it takes a
# landing step in task b, which leaves its step lock, and opens task c.
ANOTHER_TASK = """\
import sys
import time
from pathlib import Path

handshake, state = Path(sys.argv[1]), Path(sys.argv[2])
deadline = time.monotonic() + 55
while not (handshake / "waiting").is_file():
    if time.monotonic() > deadline:
        sys.exit("the run's case did not wait")
    time.sleep(0.05)
(state / "tasks" / "b").mkdir()
(state / "tasks" / "b" / "step.lock").touch()
(state / "tasks" / "c").mkdir()
(state / "tasks" / "c" / "task.json").write_text("{}")
(state / "tasks" / "c" / "sessions.jsonl").write_text("{}\\n")
(handshake / "done").touch()
"""


def test_another_tasks_acts_in_the_checkouts_state_during_a_run_do_not_fail_it(
    tmp_path: Path,
) -> None:
    scratch(tmp_path, test_meanwhile=MEANWHILE)
    run_git(tmp_path, "init", "--quiet")
    state = tmp_path / ".lem" / "state"
    (state / "tasks" / "a").mkdir(parents=True)
    handshake = tmp_path / "handshake"
    handshake.mkdir()
    other = [sys.executable, "-I", "-c", ANOTHER_TASK, str(handshake), str(state)]
    with subprocess.Popen(other, stderr=subprocess.PIPE, text=True) as acting:
        ran = run_entry(tmp_path, "--level", "unit")
        _, said = acting.communicate(timeout=60)
    assert acting.returncode == 0, said
    assert_results(ran, 0, "collected 1", "ok   unit.test_meanwhile.test_waits")
    assert ran.stderr == ""
    assert sorted(
        str(path.relative_to(state)) for path in (state / "tasks").rglob("*")
    ) == [
        "tasks/a",
        "tasks/b",
        "tasks/b/step.lock",
        "tasks/c",
        "tasks/c/sessions.jsonl",
        "tasks/c/task.json",
    ]


# Cases that open a task with the scratch checkout's own state as its place, through the store
# and through a command of Lem run in the checkout.
OPENING = """\
import os
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

sys.path.insert(0, {tests!r})
from fakes.records import record
from lem.kernel.errors import Fault
from lem.store import tasks

CHECKOUT = Path(os.environ["CALLER_HOME"]).parent


def test_store():
    with suppress(Fault):
        tasks.create(CHECKOUT / ".lem" / "state", record("x"))


def test_command():
    subprocess.run(
        [sys.prefix + "/bin/lem", "task", "open", "y", "--ask", "a probe"],
        cwd=CHECKOUT, capture_output=True, check=False, timeout=60,
    )
"""


def test_a_case_that_opens_a_task_in_the_checkouts_own_state_fails_the_run(
    tmp_path: Path,
) -> None:
    scratch(tmp_path, test_opening=OPENING.format(tests=str(TESTS)))
    run_git(tmp_path, "init", "--quiet")
    state = tmp_path / ".lem" / "state"
    (state / "tasks" / "a").mkdir(parents=True)
    ran = run_entry(tmp_path, "--level", "unit")
    lines = ran.stdout.splitlines()
    assert ran.returncode == 1, ran.stdout + ran.stderr
    for case, path in (
        ("store", state.resolve()),
        ("command", tmp_path.resolve()),
    ):
        said = f"FAIL unit.test_opening.test_{case}: a test reached {path}, outside its own "
        assert any(line.startswith(said) for line in lines), ran.stdout
    assert lines[-1] == "total: collected 2, passed 0, skipped 0, failed 2"
    assert sorted(path.name for path in (state / "tasks").iterdir()) == ["a"]


def test_a_level_of_a_full_run_writes_its_counts_and_prints_no_total(
    tmp_path: Path,
) -> None:
    counts = tmp_path / "counts.json"
    with redirect_stdout(StringIO()) as output:
        lines = Lines(Path(), counts_file=counts, part=True)
        lines.collected(["tests/unit/test_good.py::test_pass"])
        lines.counts["ok"] = 1
        lines.results.add("tests/unit/test_good.py::test_pass")
        lines.pytest_sessionfinish(
            Mock(spec=pytest.Session, exitstatus=pytest.ExitCode.OK)
        )
    assert output.getvalue() == "collected 1\n"
    assert json.loads(counts.read_text()) == {
        "collected": 1,
        "passed": 1,
        "skipped": 0,
        "failed": 0,
        "uncollected": 0,
        "problems": 0,
        levels.FAILED_CASES: [],
    }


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


PASSING = "def test_pass():\n    pass\n"


def full_scratch(work: Path, files: dict[str, str], gate: str = PASSING) -> Path:
    """A scratch checkout for a full run: its gates file holds `gate`, and each of `files`,
    named by its path in the folder of tests (`unit/test_a.py`), holds its text."""
    tests = scratch(work, next(iter(files)).split("/")[0])
    (tests / "gates.py").write_text(gate)
    for name, text in files.items():
        (tests / name).parent.mkdir(exist_ok=True)
        (tests / name).write_text(text)
    return tests


def ran_levels(work: Path) -> list[list[str]]:
    """The lines of the file `ran`, each split into its level, worker and count of workers."""
    ran = work / "ran"
    return (
        [line.split() for line in ran.read_text().splitlines()] if ran.exists() else []
    )


def test_a_full_run_runs_each_level_as_it_runs_alone_and_adds_them_up(
    tmp_path: Path,
) -> None:
    full_scratch(
        tmp_path,
        {
            "unit/test_a.py": recorded("unit", 3),
            "model/test_b.py": recorded("model", 2),
            "journeys/test_c.py": recorded("journeys", 1),
        },
        gate=recorded("gates", 1),
    )
    ran = run_entry(tmp_path, "--level", "full")
    assert ran.returncode == 0, ran.stdout + ran.stderr
    said = ran.stdout.splitlines()
    assert [line for line in said if line.startswith("level ")] == [
        "level gates: collected 1, passed 1, skipped 0, failed 0",
        "level unit: collected 3, passed 3, skipped 0, failed 0",
        "level model: collected 2, passed 2, skipped 0, failed 0",
        "level histories: no folder, not run",
        "level contract: no folder, not run",
        "level journeys: collected 1, passed 1, skipped 0, failed 0",
        "level hooks: no folder, not run",
        "level browser: no folder, not run",
    ]
    assert said[-1] == "total: collected 7, passed 7, skipped 0, failed 0"
    assert [line for line in said if line.startswith("total:")] == [said[-1]]
    # Each level's line comes after its cases' lines and before the next level's.
    order = [
        line.removeprefix("ok   ").split(".")[0] if line.startswith("ok ") else line
        for line in said
        if line.startswith(("ok ", "level gates", "level unit", "level model"))
    ]
    assert order == [
        "gates",
        "level gates: collected 1, passed 1, skipped 0, failed 0",
        *["unit"] * 3,
        "level unit: collected 3, passed 3, skipped 0, failed 0",
        *["model"] * 2,
        "level model: collected 2, passed 2, skipped 0, failed 0",
        "journeys",
    ]
    cases = ran_levels(tmp_path)
    assert [level for level, _, _ in cases] == [
        "gates",
        *["unit"] * 3,
        *["model"] * 2,
        "journeys",
    ]
    for level, worker, workers in cases:
        if level in {"unit", "journeys"}:
            assert (worker[:2], workers) == ("gw", "4"), cases
        else:
            assert (worker, workers) == ("main", "1"), cases


def test_a_failed_case_fails_the_full_run_and_the_later_levels_still_run(
    tmp_path: Path,
) -> None:
    full_scratch(
        tmp_path,
        {
            "unit/test_a.py": PASSING,
            "model/test_b.py": (
                f"{PASSING}\ndef test_fail():\n    raise AssertionError('model fails')\n"
            ),
            "histories/test_c.py": PASSING,
            "hooks/test_d.py": PASSING,
            "browser/test_e.py": PASSING,
        },
    )
    ran = run_entry(tmp_path, "--level", "full")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    said = ran.stdout.splitlines()
    assert "FAIL model.test_b.test_fail: AssertionError: model fails" in said
    assert [line for line in said if line.startswith("level ")][2:] == [
        "level model: collected 2, passed 1, skipped 0, failed 1",
        "level histories: collected 1, passed 1, skipped 0, failed 0",
        "level contract: no folder, not run",
        "level journeys: no folder, not run",
        "level hooks: collected 1, passed 1, skipped 0, failed 0",
        "level browser: collected 1, passed 1, skipped 0, failed 0",
    ]
    assert said[-1] == "total: collected 7, passed 6, skipped 0, failed 1 (model 1)"


def test_a_level_that_collects_nothing_or_a_file_that_does_not_collect_fails_a_full_run(
    tmp_path: Path,
) -> None:
    full_scratch(
        tmp_path,
        {
            "unit/helper.py": "VALUE = 1\n",
            "model/test_import.py": 'raise ValueError("bad import")\n',
            "model/test_good.py": PASSING,
            "hooks/test_h.py": PASSING,
        },
    )
    ran = run_entry(tmp_path, "--level", "full")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    said = ran.stdout.splitlines()
    assert "  the selection collected no cases" in said
    assert "  collection failed: tests/model/test_import.py" in said
    assert [line for line in said if line.startswith("level ")] == [
        "level gates: collected 1, passed 1, skipped 0, failed 0",
        "level unit: collected 0, passed 0, skipped 0, failed 0",
        # A collection error stops pytest before any case runs, as in a level alone.
        "level model: collected 1, passed 0, skipped 0, failed 0, not collected 1",
        "level histories: no folder, not run",
        "level contract: no folder, not run",
        "level journeys: no folder, not run",
        "level hooks: collected 1, passed 1, skipped 0, failed 0",
        "level browser: no folder, not run",
    ]
    assert said[-1] == (
        "total: collected 3, passed 2, skipped 0, failed 0, not collected 1 (model 1), "
        "problems in unit"
    )


def test_a_level_with_no_result_fails_a_full_run_whose_later_levels_still_run(
    tmp_path: Path,
) -> None:
    full_scratch(
        tmp_path,
        {
            "model/test_exit.py": "import os\n\ndef test_exit():\n    os._exit(0)\n",
            "hooks/test_h.py": PASSING,
        },
    )
    ran = run_entry(tmp_path, "--level", "full")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    said = ran.stdout.splitlines()
    assert "level model: no result (exit 0), no completed mark" in said
    assert "level hooks: collected 1, passed 1, skipped 0, failed 0" in said
    assert said[-1] == (
        "total: collected 2, passed 2, skipped 0, failed 0, no result 1 (model)"
    )


def test_a_trip_that_no_case_took_fails_its_level_of_a_full_run(tmp_path: Path) -> None:
    full_scratch(tmp_path, {"unit/test_astray.py": ASTRAY, "hooks/test_h.py": PASSING})
    ran = run_entry(tmp_path, "--level", "full")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    said = ran.stdout.splitlines()
    assert "level unit: collected 1, passed 1, skipped 0, failed 0" in said
    assert "level hooks: collected 1, passed 1, skipped 0, failed 0" in said
    assert said[-1] == (
        "total: collected 3, passed 3, skipped 0, failed 0, problems in unit"
    )
    (trip,) = ran.stderr.splitlines()
    assert trip.startswith("FAIL a test reached /, outside its own folder "), trip
    assert trip.endswith(", and no case took it (outside every case of pytest)"), trip


LOCK_HELD = """\
import fcntl
import os
from pathlib import Path

def test_the_lock_is_held():
    here = Path(os.environ["CALLER_HOME"]).parent
    with (here / "ran").open("a") as ran:
        ran.write("held\\n")
    with (here / "tests" / "full-run.lock").open("a") as other:
        try:
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
    raise AssertionError("the full run does not hold its lock")
"""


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


def test_a_full_run_waits_for_the_lock_and_holds_it_from_its_first_level_to_its_last(
    tmp_path: Path,
) -> None:
    tests = full_scratch(tmp_path, {"browser/test_lock.py": LOCK_HELD}, gate=LOCK_HELD)
    lock = tests / "full-run.lock"
    with lock.open("a") as first:
        fcntl.flock(first, fcntl.LOCK_EX)
        entry = start_entry(tmp_path, "--level", "full")
        assert entry.stderr is not None
        wait_for(entry.stderr, f"waits for the full run that holds {lock}")
        assert entry.poll() is None
        assert not (tmp_path / "ran").exists()
    with entry:
        output, _ = entry.communicate(timeout=60)
    assert entry.returncode == 0, output
    said = output.splitlines()
    assert said[0] == "collected 1"
    assert "level gates: collected 1, passed 1, skipped 0, failed 0" in said
    assert "level browser: collected 1, passed 1, skipped 0, failed 0" in said
    assert said[-1] == "total: collected 2, passed 2, skipped 0, failed 0"
    assert (tmp_path / "ran").read_text() == "held\nheld\n"


SLEEPERS = (
    "import os\nimport time\nfrom pathlib import Path\n\n"
    "def sleep():\n"
    '    with (Path(os.environ["CALLER_HOME"]).parent / "pids").open("a") as pids:\n'
    '        pids.write(f"{os.getpid()}\\n")\n'
    "    time.sleep(60)\n\n"
) + "".join(f"def test_{n}():\n    sleep()\n\n" for n in range(8))


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


@pytest.mark.parametrize("sent_to", ["entry", "group"])
def test_a_sigterm_ends_the_level_that_runs_starts_no_later_one_and_leaves_no_worker(
    tmp_path: Path, sent_to: str
) -> None:
    # `kill PID` reaches the entry alone, which passes it on; the landing's stop reaches the
    # whole group, the entry, the level's child and its workers at once.
    full_scratch(
        tmp_path,
        {"unit/test_sleep.py": SLEEPERS, "model/test_after.py": recorded("model", 1)},
        gate=recorded("gates", 1),
    )
    pids_file = tmp_path / "pids"
    group = sent_to == "group"
    with start_entry(tmp_path, "--level", "full", own_group=group) as entry:
        deadline = time.monotonic() + 45
        pids: set[int] = set()
        while len(pids) < 4 and time.monotonic() < deadline:
            time.sleep(0.2)
            if pids_file.exists():
                pids = {int(pid) for pid in pids_file.read_text().split()}
        assert len(pids) == 4, pids
        if group:
            os.killpg(entry.pid, signal.SIGTERM)
        else:
            entry.send_signal(signal.SIGTERM)
        output, errors = entry.communicate(timeout=60)
    assert entry.returncode == 143, output + errors
    said = output.splitlines()
    assert said[-1] == "stopped during unit"
    assert said[-2].startswith("level unit: collected 8, passed 0"), said[-2]
    assert not any(line.startswith(("level model", "total:")) for line in said)
    assert [level for level, _, _ in ran_levels(tmp_path)] == ["gates"]
    assert [pid for pid in pids if alive(pid)] == []


def test_a_sigterm_while_the_full_run_waits_for_the_lock_ends_it(
    tmp_path: Path,
) -> None:
    tests = full_scratch(tmp_path, {"unit/test_a.py": recorded("unit", 1)})
    with (tests / "full-run.lock").open("a") as first:
        fcntl.flock(first, fcntl.LOCK_EX)
        with start_entry(tmp_path, "--level", "full") as entry:
            assert entry.stderr is not None
            wait_for(entry.stderr, "waits for the full run that holds")
            entry.send_signal(signal.SIGTERM)
            output, _ = entry.communicate(timeout=30)
    assert (entry.returncode, output) == (143, "stopped while it waited for the lock\n")
    assert not (tmp_path / "ran").exists()


def test_the_eslint_gate_fails_in_a_full_run_where_the_gates_level_skips_it(
    tmp_path: Path,
) -> None:
    tests = full_scratch(
        tmp_path,
        {"unit/test_a.py": PASSING},
        gate="from eslint_gate import test_eslint_holds_the_javascript_to_its_style\n",
    )
    shutil.copy(TESTS / "gates.py", tests / "eslint_gate.py")
    (tmp_path / "eslint.config.mjs").touch()
    case = "gates.test_eslint_holds_the_javascript_to_its_style"
    alone = run_entry(tmp_path, "--level", "gates")
    assert alone.returncode == 0, alone.stdout + alone.stderr
    assert f"SKIP {case}: no {tmp_path / 'node_modules' / '.bin' / 'eslint'}" in (
        alone.stdout
    )
    full = run_entry(tmp_path, "--level", "full")
    assert full.returncode == 1, full.stdout + full.stderr
    failed = [line for line in full.stdout.splitlines() if line.startswith("FAIL ")]
    assert len(failed) == 1, full.stdout
    assert failed[0].startswith(f"FAIL {case}: Failed: no ")
    assert failed[0].endswith("run npm ci at the root of the checkout")
    assert full.stdout.splitlines()[-1] == (
        "total: collected 2, passed 1, skipped 0, failed 1 (gates 1)"
    )


# The lock file of `lem serial` in a scratch checkout, which the browser level of a full run and
# of a landing holds.
SERIAL_LOCK = Path(".lem") / "state" / "locks" / "serial.lock"


def serial_lock(work: Path) -> Path:
    """The lock file of `lem serial` in the scratch checkout `work`, in a state folder made as
    Lem makes it, with its marker, so that the entry and Lem both read the folder."""
    places.state_of(work)
    lock = work / SERIAL_LOCK
    lock.parent.mkdir()
    return lock


# A case in each level but gates, each writing its level into the file `ran`.
EACH_LEVEL = {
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
}
# A site case of the browser level beside its board case, which writes `site` into the file `ran`.
SITE_CASE = {"browser/test_site_page.py": recorded("site", 1)}
FAST_RAN = ["gates", "unit", "model", "histories", "contract", "hooks"]
# The counts of a level with one case, which passed, and the fast levels' part of the last line
# of a landing in which each of them passed its one case.
ONE = "collected 1, passed 1, skipped 0, failed 0"
FAST_NAMES = ", ".join(f"{name} ({ONE})" for name in FAST_RAN)
# What the last line of every landing says of the slow levels.
AT_NIGHT = "journeys and browser run each night and before a release"


def landing_scratch(
    work: Path,
    changed: dict[str, str | None],
    *,
    fetched: bool = True,
    files: dict[str, str] | None = None,
) -> Path:
    """A scratch checkout in git with a case in each level and a site case beside the board case
    of the browser level, whose settings name main as the base
    and whose site keeps docs/plans/ off; its origin/main is its first commit when `fetched`, and
    the task's one commit writes each of `changed`, or removes it for None."""
    tests = full_scratch(
        work, {**EACH_LEVEL, **SITE_CASE, **(files or {})}, gate=recorded("gates", 1)
    )
    (work / ".lem").mkdir()
    (work / ".lem" / "settings.toml").write_text('[branch]\nbase = "main"\n')
    (work / "zensical.toml").write_text('[project]\nexclude_docs = """\n/plans/\n"""\n')
    run_git(work, "init", "--quiet")
    run_git(work, "add", "tests", ".lem", "zensical.toml")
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


def test_a_landing_of_the_app_and_a_fixture_runs_the_fast_levels_and_no_slow_case(
    tmp_path: Path,
) -> None:
    # The case of criterion 7: the branch changes the app and a fixture, and no case file of
    # tests/journeys/ or tests/browser/.
    landing_scratch(
        tmp_path,
        {
            "src/lem/board/views/cards.py": "CARDS = 1\n",
            "tests/fixtures/board.py": "BOARD = 1\n",
        },
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 0, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == FAST_RAN
    said = ran.stdout.splitlines()
    assert [line for line in said if line.startswith("level ")] == [
        f"level {name}: collected 1, passed 1, skipped 0, failed 0" for name in FAST_RAN
    ]
    assert said[-1] == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_NAMES}; {AT_NIGHT}; against origin/main"
    )


# The soft limits of a scratch checkout: nap.md over its line of 416 words and the sum of 436 over
# the total of 420, each at or under two times it (criteria 3 and 4 of
# docs/plans/2026-12-07-word-limits-are-soft.md).
SOFT_TABLE = 'total = 420\n"skills/lem/stages/nap.md" = 416\n'


def test_a_landing_names_a_changed_text_over_its_soft_word_limit_and_the_sum_last(
    tmp_path: Path,
) -> None:
    # The revision's words.py, which the entry reads the counts through. A revision without it
    # runs its own entry, whose last line has no note.
    counted = TESTS / "words.py"
    reader = {"words.py": counted.read_text()} if counted.is_file() else {}
    landing_scratch(
        tmp_path,
        {"skills/lem/stages/nap.md": "word " * 436},
        files={**reader, "unit/texts/word_limits.toml": SOFT_TABLE},
    )
    ran = run_merged(tmp_path, "--level", "landing")
    # A note fails nothing.
    assert ran.returncode == 0, ran.stdout
    assert ran.stdout.splitlines()[-1] == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_NAMES}; {AT_NIGHT}; against origin/main; "
        "over the soft word limit: skills/lem/stages/nap.md 436 of 416, ceiling 832; "
        "all texts for agents 436 of 420, ceiling 840"
    )


def test_a_landing_runs_the_tasks_own_journey_case_file_and_no_other_slow_case(
    tmp_path: Path,
) -> None:
    # The scratch's journeys level holds tests/journeys/test_journeys.py too, and its browser
    # level a board case and a site case: none of them runs, nor a browser case for a page.
    landing_scratch(
        tmp_path,
        {
            "tests/journeys/landing/test_merge.py": recorded("journeys", 2),
            "tests/journeys/conftest.py": "",
            "docs/board.md": "a page\n",
        },
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 0, ran.stdout
    cases = ran_levels(tmp_path)
    assert [level for level, _, _ in cases] == [*FAST_RAN, "journeys", "journeys"]
    # The journey case file runs on the journeys level's workers.
    for _, worker, workers in cases[len(FAST_RAN) :]:
        assert (worker[:2], workers) == ("gw", "4"), cases
    assert ran.stdout.splitlines()[-1] == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_NAMES}, journeys (tests/journeys/landing/test_merge.py: collected 2, "
        f"passed 2, skipped 0, failed 0); {AT_NIGHT}; against origin/main"
    )


def test_a_landing_that_cannot_read_its_base_runs_the_fast_levels_and_says_what_repairs_it(
    tmp_path: Path,
) -> None:
    landing_scratch(
        tmp_path,
        {"tests/journeys/test_journeys.py": recorded("journeys", 2)},
        fetched=False,
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 0, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == FAST_RAN
    last = ran.stdout.splitlines()[-1]
    assert last.startswith(
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_NAMES}; {AT_NIGHT}; no journey or browser case file of the task ran: "
        "it could not read the base origin/main (git merge-base: "
    ), last
    assert last.endswith("), and git fetch origin repairs that"), last


# A unit case that fails, beside the unit level's case that passes.
FAILING = "def test_fail():\n    raise AssertionError('unit fails')\n"


def test_a_landing_stops_at_its_first_failed_level_and_names_what_did_not_run(
    tmp_path: Path,
) -> None:
    # The case of criterion 1: the branch changes the case file tests/journeys/landing/
    # test_merge.py, which reaches the journeys level, and breaks one case of the unit level.
    landing_scratch(
        tmp_path,
        {"tests/journeys/landing/test_merge.py": recorded("journeys", 2)},
        files={"unit/test_broken.py": FAILING},
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 1, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == ["gates", "unit"]
    said = ran.stdout.splitlines()
    assert "FAIL unit.test_broken.test_fail: AssertionError: unit fails" in said
    assert [line for line in said if line.startswith("level ")] == [
        f"level gates: {ONE}",
        "level unit: collected 2, passed 1, skipped 0, failed 1",
    ]
    assert said[-1] == (
        "total: collected 3, passed 2, skipped 0, failed 1 (unit 1); "
        f"ran gates ({ONE}), unit (collected 2, passed 1, skipped 0, failed 1); "
        "failed: unit.test_broken.test_fail; "
        "did not run: model, histories, contract, hooks, "
        "journeys (tests/journeys/landing/test_merge.py); "
        f"{AT_NIGHT}; against origin/main"
    )


def test_a_trip_that_no_case_took_stops_the_landing_whose_line_still_comes_last(
    tmp_path: Path,
) -> None:
    landing_scratch(
        tmp_path,
        {"skills/lem/stages/land.md": "a step\n"},
        files={"unit/test_astray.py": ASTRAY},
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 1, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == ["gates", "unit"]
    said = ran.stdout.splitlines()
    trip = next(line for line in said if line.startswith("FAIL a test reached /"))
    assert said.index(trip) < len(said) - 1
    assert said[-1] == (
        "total: collected 3, passed 3, skipped 0, failed 0, problems in unit; "
        f"ran gates ({ONE}), unit (collected 2, passed 2, skipped 0, failed 0); "
        f"did not run: model, histories, contract, hooks; {AT_NIGHT}; against origin/main"
    )


def test_a_fast_level_with_no_folder_fails_the_landing_and_stops_it(
    tmp_path: Path,
) -> None:
    # The task removes the contract level's one case file, and with it the level's folder.
    landing_scratch(
        tmp_path,
        {
            "tests/contract/test_contract.py": None,
            "tests/journeys/test_journeys.py": recorded("journeys", 2),
        },
    )
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 1, ran.stdout
    assert [level for level, _, _ in ran_levels(tmp_path)] == [
        "gates",
        "unit",
        "model",
        "histories",
    ]
    said = ran.stdout.splitlines()
    assert "level contract: no folder, no result" in said
    assert said[-1] == (
        "total: collected 4, passed 4, skipped 0, failed 0, no result 1 (contract); "
        f"ran gates ({ONE}), unit ({ONE}), model ({ONE}), histories ({ONE}); "
        "no result: contract (no folder); "
        "did not run: hooks, journeys (tests/journeys/test_journeys.py); "
        f"{AT_NIGHT}; against origin/main"
    )


def test_a_landing_waits_for_the_browser_lock_and_says_whom_it_waits_for(
    tmp_path: Path,
) -> None:
    # Step 3 of criterion 7: the branch changes one browser case file, which runs under the
    # browser lock; the scratch's board case and site case of the browser level do not run.
    landing_scratch(
        tmp_path, {"tests/browser/test_close_refresh.py": recorded("browser", 2)}
    )
    lock = serial_lock(tmp_path)
    with checks_serial.holding(lock, "the browser level of another task"):
        entry = start_entry(tmp_path, "--level", "landing")
        assert entry.stderr is not None
        waits = wait_for(entry.stderr, "this one waits", 180)
        assert "the browser level of another task" in waits, waits
        assert entry.poll() is None
        assert "browser" not in [level for level, _, _ in ran_levels(tmp_path)]
        # Held for over a second after the wait began, so the line names the wait.
        time.sleep(1.5)
    with entry:
        output, _ = entry.communicate(timeout=120)
    assert entry.returncode == 0, output
    assert [level for level, _, _ in ran_levels(tmp_path)] == [
        *FAST_RAN,
        "browser",
        "browser",
    ]
    last = output.splitlines()[-1]
    assert re.fullmatch(
        "total: collected 8, passed 8, skipped 0, failed 0; "
        rf"ran {re.escape(FAST_NAMES)}, browser \(tests/browser/test_close_refresh.py: "
        r"collected 2, passed 2, skipped 0, failed 0\); "
        rf"{AT_NIGHT}; against origin/main; waited [1-9]\d* s for the browser lock",
        last,
    ), last


def test_a_full_run_takes_the_browser_lock_and_a_stop_ends_its_wait(
    tmp_path: Path,
) -> None:
    full_scratch(
        tmp_path,
        {
            "unit/test_a.py": recorded("unit", 1),
            "browser/test_b.py": recorded("browser", 1),
        },
    )
    lock = serial_lock(tmp_path)
    with (
        checks_serial.holding(lock, "a landing of another task"),
        start_entry(tmp_path, "--level", "full") as entry,
    ):
        assert entry.stderr is not None
        wait_for(entry.stderr, "this one waits", 120)
        entry.send_signal(signal.SIGTERM)
        output, _ = entry.communicate(timeout=60)
    assert entry.returncode == 143, output
    assert output.splitlines()[-1] == "stopped while it waited for the browser lock"
    assert [level for level, _, _ in ran_levels(tmp_path)] == ["unit"]


def test_a_full_run_in_a_checkout_with_no_state_folder_leaves_one_that_lem_reads(
    tmp_path: Path,
) -> None:
    # A fresh clone has no .lem/state/, which git ignores: the browser lock makes the folder
    # with its marker, as `lem serial` does, and Lem does not take it for the state of Lem 0.3.
    full_scratch(tmp_path, {"browser/test_b.py": recorded("browser", 1)})
    ran = run_entry(tmp_path, "--level", "full")
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert (tmp_path / SERIAL_LOCK).is_file()
    assert guard.readable(tmp_path / places.STATE) == "new"


def test_the_browser_level_alone_takes_no_lock(tmp_path: Path) -> None:
    # `lem serial` runs it under that lock already, and must not wait for itself.
    scratch(tmp_path, "browser", test_b=PASSING)
    lock = serial_lock(tmp_path)
    with checks_serial.holding(lock, "lem serial"):
        ran = run_entry(tmp_path, "--level", "browser")
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert "waits" not in ran.stderr


def test_the_eslint_gate_fails_in_a_landing_as_in_a_full_run(tmp_path: Path) -> None:
    # A landing's gates child is given the level `full`, so a worktree with no node_modules
    # fails the gate there instead of passing it by a skip.
    tests = landing_scratch(tmp_path, {"skills/lem/stages/land.md": "a step\n"})
    (tests / "gates.py").write_text(
        "from eslint_gate import test_eslint_holds_the_javascript_to_its_style\n"
    )
    shutil.copy(TESTS / "gates.py", tests / "eslint_gate.py")
    (tmp_path / "eslint.config.mjs").touch()
    ran = run_merged(tmp_path, "--level", "landing")
    assert ran.returncode == 1, ran.stdout
    case = "gates.test_eslint_holds_the_javascript_to_its_style"
    failed = [line for line in ran.stdout.splitlines() if line.startswith("FAIL ")]
    assert len(failed) == 1, ran.stdout
    assert failed[0].startswith(f"FAIL {case}: Failed: no ")
    # The gates level fails, so the run stops there.
    assert ran.stdout.splitlines()[-1] == (
        "total: collected 1, passed 0, skipped 0, failed 1 (gates 1); "
        "ran gates (collected 1, passed 0, skipped 0, failed 1); "
        f"failed: {case}; did not run: unit, model, histories, contract, hooks; "
        f"{AT_NIGHT}; against origin/main"
    )
    assert [level for level, _, _ in ran_levels(tmp_path)] == []
