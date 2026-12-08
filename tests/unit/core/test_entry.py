"""What the test entry runs for each level, how a full run reads and adds up its levels, the
full run's lock, the gates' skip, and the two commands of pyproject.toml."""

import fcntl
import json
import os
import subprocess
import sys
import threading
from pathlib import Path
from unittest.mock import Mock

import pytest

import gates
import levels
from fakes.command import Ran, lem
from lem.__main__ import RESTART_FIX, refusal
from lem.adapters import terminal_agterm
from lem.cli import lazy, version_guard
from lem.hooks import versions
from lem.kernel import paths

BIN = Path(sys.executable).parent


def test_gates_runs_the_gates_file_and_full_every_level_with_a_folder(
    tmp_path: Path,
) -> None:
    for name in ("unit", "contract"):
        (tmp_path / name).mkdir()
    gates_file = str(tmp_path / "gates.py")
    assert levels.selection(tmp_path, "gates", []) == [gates_file]
    assert levels.selection(tmp_path, "full", []) == [
        gates_file,
        str(tmp_path / "unit"),
        str(tmp_path / "contract"),
    ]


def test_a_full_run_takes_gates_then_each_level_in_order_and_names_those_with_no_folder(
    tmp_path: Path,
) -> None:
    for name in ("unit", "ledger", "contract"):
        (tmp_path / name).mkdir()
    assert levels.full_levels(tmp_path) == [
        ("gates", [str(tmp_path / "gates.py")]),
        ("unit", [str(tmp_path / "unit"), str(tmp_path / "ledger")]),
        ("model", None),
        ("histories", None),
        ("contract", [str(tmp_path / "contract")]),
        ("journeys", None),
        ("hooks", None),
        ("browser", None),
    ]
    assert levels.parallel("unit", snapshots=False) == levels.parallel(
        "journeys", snapshots=False
    )
    assert levels.parallel("unit", snapshots=False)[-1] == "4"
    for name in ("gates", "model", "histories", "contract", "hooks", "browser"):
        assert levels.parallel(name, snapshots=False) == []
    assert levels.parallel("unit", snapshots=True) == []


COUNTS = {
    "collected": 3,
    "passed": 2,
    "skipped": 0,
    "failed": 1,
    "uncollected": 0,
    "problems": 0,
}


def test_a_level_has_a_result_only_when_it_exited_marked_and_left_counts_that_read(
    tmp_path: Path,
) -> None:
    assert levels.ended_of("unit", tmp_path, -9) == levels.Ended(
        "unit", 137, why="ended by signal 9"
    )
    assert levels.ended_of("unit", tmp_path, 0) == levels.Ended(
        "unit", 0, why="no completed mark"
    )
    (tmp_path / levels.COMPLETED).touch()
    counts = tmp_path / levels.COUNTS
    for written in (None, "{", "[]", '{"collected": 1}', '{"collected": "x"}'):
        if written is not None:
            counts.write_text(written)
        assert levels.ended_of("unit", tmp_path, 1) == levels.Ended(
            "unit", 1, why="no counts"
        ), written
    # The counts without the list of the failed cases, or with a list that is not one of names.
    for cases in (None, "unit.test_a.test_fail", [1]):
        written = COUNTS if cases is None else {**COUNTS, levels.FAILED_CASES: cases}
        counts.write_text(json.dumps(written))
        assert levels.ended_of("unit", tmp_path, 1) == levels.Ended(
            "unit", 1, why="no counts"
        ), cases
    counts.write_text(
        json.dumps({**COUNTS, levels.FAILED_CASES: ["unit.test_a.test_fail"]})
    )
    assert levels.ended_of("unit", tmp_path, 1) == levels.Ended(
        "unit", 1, COUNTS, cases=("unit.test_a.test_fail",)
    )


def test_the_total_adds_up_the_levels_and_names_each_that_failed() -> None:
    green = {**COUNTS, "passed": 3, "failed": 0}
    gates = levels.Ended("gates", 0, {**green, "collected": 1, "passed": 1})
    model = levels.Ended("model", 1, COUNTS)
    assert levels.level_line(model) == (
        "level model: collected 3, passed 2, skipped 0, failed 1"
    )
    assert (gates.failed, model.failed) == (False, True)
    assert levels.total_line([gates]) == (
        "total: collected 1, passed 1, skipped 0, failed 0"
    )
    assert levels.total_line([gates, model]) == (
        "total: collected 4, passed 3, skipped 0, failed 1 (model 1)"
    )
    uncollected = levels.Ended(
        "hooks",
        1,
        {**green, "collected": 1, "passed": 1, "uncollected": 2, "problems": 3},
    )
    assert levels.level_line(uncollected) == (
        "level hooks: collected 1, passed 1, skipped 0, failed 0, not collected 2"
    )
    empty = levels.Ended("unit", 1, dict.fromkeys(levels.COUNTED, 0) | {"problems": 1})
    crashed = levels.Ended("browser", 3, green)
    lost = levels.Ended("journeys", 137, why="ended by signal 9")
    assert levels.level_line(lost) == (
        "level journeys: no result (exit 137), ended by signal 9"
    )
    ended = [gates, empty, model, lost, uncollected, crashed]
    assert all(one.failed for one in ended[1:])
    assert levels.total_line(ended) == (
        "total: collected 8, passed 7, skipped 0, failed 1 (model 1), "
        "not collected 2 (hooks 2), problems in unit, browser, no result 1 (journeys)"
    )
    # A level that left a trip of the fence no case took fails with every case passed.
    strayed = levels.Ended("contract", 0, green, untaken=True)
    assert strayed.failed
    assert levels.total_line([gates, strayed]) == (
        "total: collected 4, passed 4, skipped 0, failed 0, problems in contract"
    )


def test_a_level_runs_its_folder_or_the_paths_inside_it(tmp_path: Path) -> None:
    case = tmp_path / "unit" / "core" / "test_a.py"
    case.parent.mkdir(parents=True)
    case.touch()
    assert levels.selection(tmp_path, "unit", []) == [str(tmp_path / "unit")]
    assert levels.selection(tmp_path, "unit", [str(case), f"{case}::test_b[1]"]) == [
        str(case.resolve()),
        f"{case.resolve()}::test_b[1]",
    ]


def test_the_ledgers_cases_are_part_of_the_unit_level(tmp_path: Path) -> None:
    (tmp_path / "unit").mkdir()
    check = tmp_path / "ledger" / "test_check.py"
    check.parent.mkdir()
    check.touch()
    assert levels.selection(tmp_path, "unit", []) == [
        str(tmp_path / "unit"),
        str(tmp_path / "ledger"),
    ]
    assert levels.selection(tmp_path, "unit", [str(check)]) == [str(check.resolve())]
    assert str(tmp_path / "ledger") in levels.selection(tmp_path, "full", [])
    (tmp_path / "model").mkdir()
    with pytest.raises(levels.WrongCall, match="is not in"):
        levels.selection(tmp_path, "model", [str(check)])


def test_a_selection_the_entry_cannot_run_is_refused_with_its_fix(
    tmp_path: Path,
) -> None:
    (tmp_path / "unit").mkdir()
    (tmp_path / "contract").mkdir()
    for level, given, said in (
        ("gates", ["x"], "takes no paths"),
        ("full", ["x"], "takes no paths"),
        ("unit", [str(tmp_path / "contract")], "is not in"),
        ("unit", [str(tmp_path / "unit" / "gone.py")], "does not exist"),
        ("model", [], "has no case yet"),
    ):
        with pytest.raises(levels.WrongCall, match=said):
            levels.selection(tmp_path, level, given)


def test_only_a_full_run_takes_the_machine_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert Path("/tmp/lem-full-run.lock") == levels.FULL_LOCK
    lock = tmp_path / "full.lock"
    monkeypatch.setattr(levels, "FULL_LOCK", lock)
    with levels.lock_of("unit"):
        assert not lock.exists()
    with (
        levels.lock_of("full"),
        lock.open("a") as other,
        pytest.raises(BlockingIOError),
    ):
        fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)


def test_a_full_run_waits_while_another_holds_the_lock(
    tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    lock = tmp_path / "full.lock"
    entered = threading.Event()

    def second_run() -> None:
        with levels.full_run_lock(lock):
            entered.set()

    with lock.open("a") as first:
        fcntl.flock(first, fcntl.LOCK_EX)
        waiting = threading.Thread(target=second_run)
        waiting.start()
        assert not entered.wait(0.5)
        fcntl.flock(first, fcntl.LOCK_UN)
    assert entered.wait(30)
    waiting.join()
    assert f"waits for the full run that holds {lock}" in capfd.readouterr().err


def test_the_eslint_gate_skips_with_no_configuration_and_no_node_modules_but_in_full(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    unit, full = (
        Mock(getoption=Mock(return_value=level)) for level in ("unit", "full")
    )
    with pytest.raises(pytest.skip.Exception, match="no eslint"):
        gates.test_eslint_holds_the_javascript_to_its_style(unit)
    (tmp_path / "eslint.config.mjs").touch()
    with pytest.raises(pytest.skip.Exception, match="npm ci"):
        gates.test_eslint_holds_the_javascript_to_its_style(unit)
    with pytest.raises(pytest.fail.Exception, match="npm ci"):
        gates.test_eslint_holds_the_javascript_to_its_style(full)


def test_lem_runs_the_command_tree_and_lem_hook_says_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # `lem help` is what the tree answers, the stub's 2 and nothing, or the tree's help: the
    # command prints what the tree prints in this process, whichever is on the branch.
    expected = lazy.main(["help"])
    printed = capsys.readouterr()
    ran = lem("help", cwd=tmp_path)
    assert (ran.code, ran.stdout) == (expected, printed.out)
    hook = subprocess.run(
        [BIN / "lem-hook"], capture_output=True, text=True, check=False, timeout=30
    )
    assert (hook.returncode, hook.stdout, hook.stderr) == (0, "", "")


def test_a_commands_output_is_read_as_its_envelope(tmp_path: Path) -> None:
    printed = Ran(args=("x",), code=0, stdout='{"ok":true,"result":[1,2]}', stderr="")
    assert printed.envelope() == {"ok": True, "result": [1, 2]}
    assert printed.result() == [1, 2]
    text = Ran(args=("help",), code=0, stdout="Usage: lem [OPTIONS]\n", stderr="")
    with pytest.raises(AssertionError, match="printed no JSON object"):
        text.envelope()
    with pytest.raises(AssertionError, match="gave no result"):
        Ran(args=("x",), code=1, stdout='{"ok":false}', stderr="").result()


def plugin_of(folder: Path, version: str) -> Path:
    """A plugin folder whose manifest says `version`."""
    (folder / ".claude-plugin").mkdir(parents=True)
    (folder / ".claude-plugin" / "plugin.json").write_text(
        f'{{"version": "{version}"}}'
    )
    return folder


def test_a_plugin_of_another_version_stops_every_command_but_the_first_answers(
    tmp_path: Path,
) -> None:
    own = versions.version_of(str(paths.root()))
    old = plugin_of(tmp_path / "old", "0.0.1")
    env = {**os.environ, "LEM_PLUGIN_ROOT": str(old)}
    stopped = lem("land", "checks", "fix-the-login", cwd=tmp_path, env=env)
    assert stopped.code == 1
    refused = stopped.envelope()
    assert refused["ok"] is False
    assert refused["refusal"] == {
        "code": "version",
        "why": f"lem: Lem's plugin 0.0.1 ({old}) is behind Lem's app {own}; the owner "
        "runs `claude plugin update lem@lem` and starts the session again",
        "fix": "the owner updates the half that is behind and starts the session again",
    }
    for first in ((), ("doctor",), ("version",), ("help",), ("-h",), ("--help",)):
        assert '"code":"version"' not in lem(*first, cwd=tmp_path, env=env).stdout
    for repo in (("--repo", str(tmp_path)), (f"--repo={tmp_path}",)):
        assert (
            '"code":"version"' not in lem(*repo, "doctor", cwd=tmp_path, env=env).stdout
        )
        assert '"code":"version"' not in lem(*repo, cwd=tmp_path, env=env).stdout
        behind = lem(*repo, "land", "checks", "fix-the-login", cwd=tmp_path, env=env)
        assert '"code":"version"' in behind.stdout
    same = plugin_of(tmp_path / "same", own)
    agreed = {**os.environ, "LEM_PLUGIN_ROOT": str(same)}
    assert '"code":"version"' not in lem("land", cwd=tmp_path, env=agreed).stdout


def test_in_a_tasks_session_a_landing_command_names_the_hand_over_which_answers(
    tmp_path: Path,
) -> None:
    own = versions.version_of(str(paths.root()))
    old = plugin_of(tmp_path / "old", "0.0.1")
    env = {
        **os.environ,
        "LEM_PLUGIN_ROOT": str(old),
        "LEM_TASK": "fix-the-login",
        "AGTERM_SESSION_ID": "S-1",
    }
    stopped = lem("land", "checks", "fix-the-login", cwd=tmp_path, env=env)
    assert stopped.code == 1
    refused = stopped.envelope()["refusal"]
    assert isinstance(refused, dict)
    assert refused["code"] == "version"
    assert refused["why"] == (
        f"lem: Lem's plugin 0.0.1 ({old}) is behind Lem's app {own}; the owner runs "
        "`claude plugin update lem@lem` and the task goes on in a fresh session of the "
        "same phase"
    )
    fix = refused["fix"]
    assert "starts the session again" not in fix
    steps = [
        "A builder or another subagent does none of this",
        "that command is the owner's: say it in one line, and stop",
        "1. Wait until each builder, subagent and test run",
        "2. Commit the finished work",
        "3. Write `handoff.md` in the task directory",
        "`task: fix-the-login · from PHASE · written: YYYY-MM-DDTHH:MMZ`",
        "`## Settled`, `## Open`, `## Next step`, `## Failed` and `## Changed files`",
        "Under `## Changed files`, one line for each file not committed yet",
        "the committed work on one line by its commits",
        "`none` when this session changed no file",
        "4. Run `lem session next fix-the-login --update`",
        (
            "5. Run `lem session close fix-the-login --session S-1 --why handoff "
            "--when-unselected` in the background"
        ),
    ]
    assert all(step in fix for step in steps), fix
    assert [fix.index(step) for step in steps] == sorted(
        fix.index(step) for step in steps
    )
    landing = (
        ["land", "next", "fix-the-login"],
        ["land", "merge", "fix-the-login", "--by", "merger"],
        ["land", "propose", "fix-the-login"],
        ["--repo", str(tmp_path), "land", "start", "fix-the-login"],
        ["task", "move", "fix-the-login", "ready"],
        ["task", "span", "fix-the-login", "task", "start", "--of", "1/2"],
        ["task", "span", "fix-the-login", "task", "end", "--of", "1/2"],
        ["task", "span", "end", "lead", "start", "--by", "session"],
        ["session", "next", "fix-the-login", "--same"],
        ["session", "next", "fix-the-login", "--", "--update"],
        ["session", "close", "fix-the-login", "--why", "handoff"],
        ["session", "close", "fix-the-login", "--session", "S-2", "--why", "handoff"],
        ["session", "list"],
        ["session", "open", "fix-the-login"],
        ["session", "wake", "fix-the-login", "--why", "owner"],
    )
    for argv in landing:
        envelope = refusal(argv, env)
        assert envelope is not None, argv
        assert envelope.refusal is not None
        assert envelope.refusal.code == "version"
    handing = (
        ["session", "next", "fix-the-login", "--update"],
        ["--repo", str(tmp_path), "session", "next", "fix-the-login", "--update"],
        ["session", "next", "--update", "fix-the-login"],
        ["session", "close", "fix-the-login", "--session", "s-1", "--why", "handoff"],
        ["session", "close", "fix-the-login", "--session=S-1", "--why", "handoff"],
        ["session", "handoff", "fix-the-login", "--check"],
        ["task", "show", "fix-the-login"],
    )
    for argv in handing:
        assert refusal(argv, env) is None, argv
    answered = lem(
        "session", "next", "fix-the-login", "--update", cwd=tmp_path, env=env
    )
    assert '"code":"version"' not in answered.stdout
    outside = {**env, "LEM_TASK": ""}
    restart = refusal(["land", "next", "fix-the-login"], outside)
    assert restart is not None
    assert restart.refusal is not None
    assert restart.refusal.fix == RESTART_FIX


def test_the_line_names_the_half_that_is_behind(tmp_path: Path) -> None:
    plugin = plugin_of(tmp_path / "plugin", "2.0.0")
    app = plugin_of(tmp_path / "app", "1.9.0")
    assert versions.behind(str(plugin), str(plugin)) is None
    assert "Lem's app 1.9.0" in (versions.behind(str(plugin), str(app)) or "")
    assert "brew upgrade" in (versions.behind(str(plugin), str(app)) or "")
    broken = tmp_path / "broken"
    (broken / ".claude-plugin").mkdir(parents=True)
    (broken / ".claude-plugin" / "plugin.json").write_text("{")
    said = versions.behind(str(broken), str(app)) or ""
    assert "are two versions" in said
    assert "unreadable" in said


def test_the_guard_reads_the_pane_by_the_terminals_own_variables() -> None:
    assert version_guard.CALLERS == terminal_agterm.CALLERS
