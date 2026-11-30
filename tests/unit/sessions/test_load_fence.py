"""The rules of the load fence's hook, called as functions: which parts of a Bash line are test
runs, the line offered back with `lem fence -- `, the words of the deny, the load and the number
as the gate reads them, and each case in which it says nothing."""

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


def test_the_deny_names_the_load_the_number_and_the_line_that_waits() -> None:
    said = json.loads(load_fence.denied(118.0, 40.0, FENCED))
    decision = said["hookSpecificOutput"]
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "deny"
    reason = decision["permissionDecisionReason"]
    assert reason.startswith("The load is 118, above 40, so Lem's load fence held")
    assert f"wait in the background as `{FENCED}`" in reason
    assert "below 40" in reason
    assert "background command" in reason
    assert "\n" not in reason
    at = json.loads(load_fence.denied(40.0, 40.0, FENCED))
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
    ("body", "marked", "start"),
    [
        (None, True, 40.0),
        ("[serve]\nport = 4536\n", True, 40.0),
        ("[load]\nstart = 12\n", True, 12.0),
        ("[load]\nstart = 0\n", True, 0.0),
        ("[load]\nstart = 12\n", False, 40.0),
    ],
)
def test_the_number_is_the_machines_load_start(
    tmp_path: Path, body: str | None, *, marked: bool, start: float
) -> None:
    assert load_fence.start_of(home(tmp_path, body, marked=marked)) == start


def test_a_relative_home_or_a_number_of_another_kind_is_no_fence(
    tmp_path: Path,
) -> None:
    assert load_fence.start_of({"XDG_CONFIG_HOME": "config"}) == 0
    with pytest.raises(TypeError):
        load_fence.start_of(home(tmp_path, "[load]\nstart = 'high'\n"))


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


def test_a_test_run_of_a_task_at_a_high_load_is_denied_with_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = checkout(tmp_path, LISTED)
    said = held(monkeypatch, home(tmp_path, None), bash(folder, RUN), 118.0)
    reason = json.loads(said)["hookSpecificOutput"]["permissionDecisionReason"]
    assert reason.startswith("The load is 118, above 40")
    assert f"`{FENCED}`" in reason


def test_below_the_number_or_with_a_start_of_0_a_test_run_is_left_alone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = checkout(tmp_path, LISTED)
    assert held(monkeypatch, home(tmp_path, None), bash(folder, RUN), 12.0) == ""
    assert held(monkeypatch, home(tmp_path, None), bash(folder, RUN), 39.9) == ""
    zero = home(tmp_path / "zero", "[load]\nstart = 0\n")
    assert held(monkeypatch, zero, bash(folder, RUN), 118.0) == ""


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
