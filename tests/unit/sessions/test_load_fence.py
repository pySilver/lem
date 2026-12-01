"""The rules of the load fence's hook, called as functions: which parts of a Bash line are test
runs, past the wrapper words `timeout N`, `time` and `env NAME=VALUE`, the line offered back with
`lem fence -- `, the words of the deny, the load, the number and the places as the gate reads
them, and each case in which it says nothing."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.app.landing import checks_gate
from lem.hooks import git_files, load_fence, raw, shell_parts, team_file, test_runs
from lem.kernel import folders
from lem.settings import machine

if TYPE_CHECKING:
    from pathlib import Path

TEST = ".venv/bin/python -I -B tests"
RUN = f"{TEST} --level unit tests/unit/landing/test_checks.py"
FENCED = f"lem fence -- {RUN}"
ENTRIES = test_runs.entries_of([TEST])
SLUG = "export-notes"


def offered(line: str) -> str | None:
    """The line the fence offers for `line` with the settings' one entry `TEST`."""
    return test_runs.offered(line, ENTRIES)


@pytest.mark.parametrize(
    "line",
    ["git status", "ruff check src", ".venv/bin/zensical build --clean"],
)
def test_a_command_that_is_no_test_run_is_offered_nothing(line: str) -> None:
    assert offered(line) is None


def test_a_test_run_alone_comes_back_with_lem_fence_before_it() -> None:
    assert offered(RUN) == FENCED


@pytest.mark.parametrize(
    ("line", "back"),
    [
        (f"cd /w && {RUN} | tail -5", f"cd /w && {FENCED} | tail -5"),
        (f"cd /w\n{RUN}", f"cd /w\n{FENCED}"),
        (f"NAME=1 OTHER='a b' {RUN}", f"NAME=1 OTHER='a b' {FENCED}"),
        (f"/Users/x/wt/{RUN}", f"lem fence -- /Users/x/wt/{RUN}"),
        (f"./{RUN}", f"lem fence -- ./{RUN}"),
        (f"{RUN} 2>&1 | tail", f"{FENCED} 2>&1 | tail"),
        (f"{RUN} &> log", f"{FENCED} &> log"),
        (f"echo $({RUN})", f"echo $({FENCED})"),
        (f"(cd /w; {RUN})", f"(cd /w; {FENCED})"),
        (f"git status; {RUN} || {RUN}", f"git status; {FENCED} || {FENCED}"),
        (f"{TEST} \\\n  --level unit", f"lem fence -- {TEST} \\\n  --level unit"),
    ],
)
def test_each_test_part_of_a_line_gets_lem_fence_and_the_rest_stays(
    line: str, back: str
) -> None:
    assert offered(line) == back


@pytest.mark.parametrize(
    "line",
    [
        f"printf '%s\\n' ';' {RUN}",
        f'printf "%s\\n" "&& {RUN}"',
        f"printf '%s\\n' ready # ; {RUN}",
        f"lem fence -- '... && {RUN}'",
        f"lem fence -- {RUN}",
        f"lem serial -- lem fence -- {RUN}",
        f"lem --repo /w serial -- lem fence -- {RUN}",
        f"lem fence -- lem --repo /w serial -- {RUN}",
        f"echo {RUN}",
        ".venv/bin/python -I tests",
        "/opt/x.venv/bin/python -I -B tests",
    ],
)
def test_data_a_comment_a_fenced_run_and_another_command_are_no_test_run(
    line: str,
) -> None:
    assert offered(line) is None


@pytest.mark.parametrize(
    ("line", "back"),
    [
        (f"lem serial -- {RUN}", f"lem fence -- lem serial -- {RUN}"),
        (
            f"lem --repo /w serial -- {RUN}",
            f"lem fence -- lem --repo /w serial -- {RUN}",
        ),
        (
            f"lem --repo=/w serial -- {RUN}",
            f"lem fence -- lem --repo=/w serial -- {RUN}",
        ),
        (
            f"/opt/homebrew/bin/lem --repo /w serial -- {RUN}",
            f"lem fence -- /opt/homebrew/bin/lem --repo /w serial -- {RUN}",
        ),
        (
            f"cd /w && NAME=1 lem serial -- {RUN}",
            f"cd /w && NAME=1 lem fence -- lem serial -- {RUN}",
        ),
    ],
)
def test_a_serial_test_run_gets_the_fence_outside_the_lock(
    line: str, back: str
) -> None:
    assert offered(line) == back


@pytest.mark.parametrize(
    ("line", "back"),
    [
        (
            f"timeout 900 lem serial -- {RUN}",
            f"lem fence -- timeout 900 lem serial -- {RUN}",
        ),
        (
            f"timeout -s KILL -k 5 600 {RUN}",
            f"lem fence -- timeout -s KILL -k 5 600 {RUN}",
        ),
        (
            f"timeout --preserve-status 10m {RUN}",
            f"lem fence -- timeout --preserve-status 10m {RUN}",
        ),
        (f"time {RUN}", f"lem fence -- time {RUN}"),
        (f"time -p {RUN}", f"lem fence -- time -p {RUN}"),
        (f"env LEM_X=1 B=2 {RUN}", f"lem fence -- env LEM_X=1 B=2 {RUN}"),
        (f"/usr/bin/env A=1 time {RUN}", f"lem fence -- /usr/bin/env A=1 time {RUN}"),
        (
            f"lem serial -- timeout 900 {RUN}",
            f"lem fence -- lem serial -- timeout 900 {RUN}",
        ),
        (
            f"cd /w && A=1 timeout 900 {RUN}",
            f"cd /w && A=1 lem fence -- timeout 900 {RUN}",
        ),
    ],
)
def test_a_test_run_behind_a_wrapper_word_gets_the_fence_before_the_wrapper(
    line: str, back: str
) -> None:
    assert offered(line) == back


@pytest.mark.parametrize(
    "line",
    [
        f"timeout 900 lem fence -- {RUN}",
        f"time lem serial -- lem fence -- {RUN}",
        "timeout 900 ruff check src",
        f"env -i {RUN}",
        f"nice {RUN}",
        f"bash -c '{RUN}'",
    ],
)
def test_a_fenced_run_another_command_or_another_wrapper_behind_a_wrapper_gets_nothing(
    line: str,
) -> None:
    assert offered(line) is None


@pytest.mark.parametrize(
    "line",
    [
        f"cat > notes.md <<EOF\n{RUN}\nEOF",
        f"cat <<'EOF'\n{RUN}\nEOF",
        f'cat << "EOF" > notes.md\n{RUN}\nEOF',
        f"cat <<-EOF\n\t{RUN}\n\tEOF",
        f"git commit -F - <<'EOF'\nfix(x): y\n\n- `{TEST} --level landing`: green\nEOF",
        f"cat <<A <<B\n{RUN}\nA\n{RUN}\nB",
        f"cat <<EOF\n{RUN}",
    ],
)
def test_the_body_of_a_here_document_is_data_and_no_test_run(line: str) -> None:
    assert offered(line) is None


@pytest.mark.parametrize(
    ("line", "back"),
    [
        (f"cat <<EOF > a\n{RUN}\nEOF\n{RUN}", f"cat <<EOF > a\n{RUN}\nEOF\n{FENCED}"),
        (f"cat <<-EOF\n\tEOF\n{RUN}", f"cat <<-EOF\n\tEOF\n{FENCED}"),
        (f"{RUN} <<EOF\n{RUN}\nEOF", f"{FENCED} <<EOF\n{RUN}\nEOF"),
        (f"cat <<< {RUN}; {RUN}", f"cat <<< {RUN}; {FENCED}"),
        (f"{RUN}; cat <<EOF", f"{FENCED}; cat <<EOF"),
    ],
)
def test_a_test_run_beside_a_here_document_still_gets_lem_fence(
    line: str, back: str
) -> None:
    assert offered(line) == back


def committed(body: str) -> str:
    """A commit of `body` in Claude Code's usual form, a quoted here-document in `"$(...)"`."""
    return f"git commit -m \"$(cat <<'EOF'\n{body}\nEOF\n)\""


@pytest.mark.parametrize(
    "line",
    [
        committed(
            f'docs: AGENTS.md says "run `{RUN}` after each edit"\n\nCo-Authored-By: x'
        ),
        committed(f'a 12" screen\n{RUN}\nthe owner said "A3 no'),
        f'out="$({RUN})"',
        f'echo "`{RUN}`"; {RUN}',
    ],
)
def test_a_line_with_shell_code_inside_double_quotes_is_offered_nothing(
    line: str,
) -> None:
    assert shell_parts.parts(line) == []
    assert offered(line) is None


def test_the_scanner_keeps_where_each_word_starts_and_takes_its_quotes_away() -> None:
    assert shell_parts.parts("a 'b c' d\\\ne && f # g\nh") == [
        [(0, "a"), (2, "b c"), (8, "de")],
        [(16, "f")],
        [(22, "h")],
    ]
    assert shell_parts.parts("echo a#b '#c'") == [[(0, "echo"), (5, "a#b"), (9, "#c")]]
    with pytest.raises(ValueError, match="quotation"):
        shell_parts.parts("echo 'open")


def test_the_entries_are_the_words_of_each_listed_command() -> None:
    assert test_runs.entries_of([TEST, "", "pytest -x", 3]) == (
        (".venv/bin/python", "-I", "-B", "tests"),
        ("pytest", "-x"),
    )
    with pytest.raises(TypeError):
        test_runs.entries_of(TEST)


def test_the_deny_names_the_line_that_waits_for_a_place() -> None:
    said = json.loads(load_fence.denied(12.0, 40.0, 2, FENCED))
    decision = said["hookSpecificOutput"]
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "deny"
    reason = decision["permissionDecisionReason"]
    assert reason.startswith(
        "Lem counts the heavy test runs of this machine (2 at one time), so a test run of a "
        f"task's agent goes through `lem fence -- `: run `{FENCED}`. It waits for a place,"
    )
    assert reason.count("`lem fence -- ") == 2
    assert "background command" in reason
    assert "\n" not in reason


def test_with_no_count_the_deny_names_the_load_and_the_number() -> None:
    said = json.loads(load_fence.denied(118.0, 40.0, 0, FENCED))
    reason = said["hookSpecificOutput"]["permissionDecisionReason"]
    assert reason.startswith(
        "The load is 118, above 40, so a test run of a task's agent"
    )
    assert f"run `{FENCED}`. It waits until the load is below 40," in reason
    at = json.loads(load_fence.denied(40.0, 40.0, 0, FENCED))
    assert (
        "The load is 40, at 40" in at["hookSpecificOutput"]["permissionDecisionReason"]
    )


def test_the_hook_and_the_gate_read_the_load_alike(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("os.getloadavg", lambda: (39.96, 0.0, 0.0))
    assert load_fence.load_now() == checks_gate.load_now() == 40.0
    assert not load_fence.load_now() < load_fence.LOAD_START
    assert load_fence.LOAD_START == machine.LOAD_START
    assert load_fence.LOAD_SLOTS == machine.LOAD_SLOTS


def home(tmp_path: Path, body: str | None, *, marked: bool = True) -> dict[str, str]:
    """An environment whose Lem home holds `machine.toml` with `body` (none when None)."""
    folder = tmp_path / "config" / "lem"
    folder.mkdir(parents=True, exist_ok=True)
    if marked:
        (folder / folders.MARKER).write_bytes(folders.FORM)
    if body is not None:
        (folder / "machine.toml").write_text(body)
    return {"XDG_CONFIG_HOME": str(tmp_path / "config"), "LEM_TASK": SLUG}


@pytest.mark.parametrize(
    ("body", "marked", "levels"),
    [
        (None, True, (40.0, 2)),
        ("[serve]\nport = 4536\n", True, (40.0, 2)),
        ("[load]\nstart = 12\n", True, (12.0, 2)),
        ("[load]\nstart = 0\nslots = 0\n", True, (0.0, 0)),
        ("[load]\nslots = 1\n", True, (40.0, 1)),
        ("[load]\nstart = 12\n", False, (40.0, 2)),
    ],
)
def test_the_numbers_are_the_machines_load_start_and_slots(
    tmp_path: Path, body: str | None, *, marked: bool, levels: tuple[float, int]
) -> None:
    assert load_fence.levels_of(home(tmp_path, body, marked=marked)) == levels


def test_a_relative_home_or_a_number_of_another_kind_is_no_fence(
    tmp_path: Path,
) -> None:
    assert load_fence.levels_of({"XDG_CONFIG_HOME": "config"}) == (0, 0)
    with pytest.raises(TypeError):
        load_fence.levels_of(home(tmp_path, "[load]\nstart = 'high'\n"))
    with pytest.raises(TypeError):
        load_fence.levels_of(home(tmp_path / "half", "[load]\nslots = 1.5\n"))


def checkout(tmp_path: Path, settings: str) -> Path:
    """A main checkout that uses this Lem, with the team's file `settings` and no base."""
    folder = tmp_path / "repo"
    (folder / ".git").mkdir(parents=True)
    (folder / ".lem" / "state").mkdir(parents=True)
    (folder / ".lem" / "state" / folders.MARKER).write_bytes(folders.FORM)
    (folder / ".lem" / "settings.toml").write_text(settings)
    return folder


def bash(folder: Path | str, command: str) -> raw.Event:
    """A PreToolUse event of a Bash call in `folder`."""
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "run the tests"},
        "cwd": str(folder),
    }


def held(
    monkeypatch: pytest.MonkeyPatch,
    environ: dict[str, str],
    event: raw.Event,
    load: float,
) -> str:
    """What the hook says for `event` at the load `load`."""
    monkeypatch.setattr(load_fence, "load_now", lambda: load)
    monkeypatch.setattr(raw, "event", lambda: event)
    return load_fence.answer(environ, None)


LISTED = f'[checks]\ntests = ["{TEST}"]\n'


def test_a_test_run_of_a_task_is_denied_with_its_line_at_any_load(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = checkout(tmp_path, LISTED)
    for load in (0.5, 12.0, 118.0):
        said = held(monkeypatch, home(tmp_path, None), bash(folder, RUN), load)
        reason = json.loads(said)["hookSpecificOutput"]["permissionDecisionReason"]
        assert reason.startswith("Lem counts the heavy test runs of this machine")
        assert f"`{FENCED}`" in reason


def test_a_wrapped_serial_test_run_is_denied_with_the_fences_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = checkout(tmp_path, LISTED)
    typed = f"timeout 900 lem serial -- {RUN}"
    said = held(monkeypatch, home(tmp_path, None), bash(folder, typed), 3.0)
    reason = json.loads(said)["hookSpecificOutput"]["permissionDecisionReason"]
    assert f"run `lem fence -- {typed}`." in reason


def test_with_no_count_a_test_run_waits_only_at_a_high_load(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = checkout(tmp_path, LISTED)
    uncounted = home(tmp_path, "[load]\nslots = 0\n")
    assert held(monkeypatch, uncounted, bash(folder, RUN), 12.0) == ""
    assert held(monkeypatch, uncounted, bash(folder, RUN), 39.9) == ""
    said = held(monkeypatch, uncounted, bash(folder, RUN), 118.0)
    reason = json.loads(said)["hookSpecificOutput"]["permissionDecisionReason"]
    assert reason.startswith("The load is 118, above 40")
    nothing = home(tmp_path / "zero", "[load]\nstart = 0\nslots = 0\n")
    assert held(monkeypatch, nothing, bash(folder, RUN), 118.0) == ""


@pytest.mark.parametrize(
    ("settings", "event"),
    [
        (LISTED, {**bash("/r", RUN), "tool_name": "Read"}),
        (LISTED, {**bash("/r", RUN), "hook_event_name": "PostToolUse"}),
        (LISTED, {**bash("/r", RUN), "tool_input": "x"}),
        (LISTED, bash("/r", "git status")),
        ("[checks]\ncommands = []\n", bash("/r", RUN)),
        ("", bash("/r", RUN)),
    ],
)
def test_another_event_another_command_or_no_list_is_left_alone(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    settings: str,
    event: raw.Event,
) -> None:
    folder = checkout(tmp_path, settings)
    placed = {**event, "cwd": str(folder)}
    assert held(monkeypatch, home(tmp_path, None), placed, 118.0) == ""


def test_a_session_that_is_no_tasks_or_a_folder_outside_lem_is_left_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = checkout(tmp_path, LISTED)
    environ = home(tmp_path, None)
    no_task = {name: value for name, value in environ.items() if name != "LEM_TASK"}
    assert held(monkeypatch, no_task, bash(folder, RUN), 118.0) == ""
    outside = tmp_path / "plain"
    outside.mkdir()
    assert held(monkeypatch, environ, bash(outside, RUN), 118.0) == ""


def test_with_no_base_the_working_file_counts(tmp_path: Path) -> None:
    folder = checkout(tmp_path, LISTED)
    assert team_file.team_text(str(folder)) == LISTED.encode()


def test_git_s_batch_answers_are_read_in_their_order() -> None:
    output = b"abc blob 5\nhello\nref:x missing\nfff tree 3\nxyz\nddd blob 0\n\n"
    assert list(git_files.blobs(output, 4)) == [b"hello", None, None, b""]
