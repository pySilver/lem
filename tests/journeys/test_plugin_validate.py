"""Claude Code's own check of the plugin, `claude plugin validate`, on the checkout.

The journeys level runs in every full run, so a plugin that Claude Code would refuse stops a
release at its first step. The check passes on exit 0, warnings included: `--strict` refuses the
root `CLAUDE.md`, the `@AGENTS.md` shim that must stay (Claude Code 2.1.339, 2026-12-08).

The check needs no login and calls no model. It runs in a home folder of its own, with no key or
token (the test entry clears them, `levels.secret_name`) and with Claude Code's model address and
proxies at a closed port. A check that needed either would fail there, so its pass is the proof.

The program is Claude Code itself at `~/.local/bin/claude` of the user's home as `pwd` gives it,
the native installer's place, and only then `claude` on the `PATH`: a `claude` on the `PATH` may
be a wrapper that reads `$HOME`, which can not start under the test's home (one exited with 126 on
2026-12-08). A machine with neither is a fault of the machine, as a missing Chromium is for the
browser level (`tests/browser/conftest.py`), and so is a program that can not start under the
test's home: the case runs `claude --version` before the check and names that fault with its fix,
never as a plugin that Claude Code refused.

Shadow CI installs Claude Code 2.1.339 with its native installer before the landing level
(`.github/workflows/shadow-ci.yml`), the version these notes name, so that its runner runs these
cases as the Mac does. That pin moves in the same change that moves the version these notes name,
and `tests/unit/core/test_repository.py` holds the two equal.

A refusal is read by its exit and by the field Claude Code names, never by its whole sentence: a
new wording of Claude Code is no defect of Lem and must not stop a release.
"""

import json
import os
import pwd
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from levels import secret_name

CHECKOUT = Path(__file__).resolve().parents[2]
CLOSED_PORT = "http://127.0.0.1:9"
INSTALL = "curl -fsSL https://claude.ai/install.sh | bash"
MISSING = f"Claude Code is missing. Run {INSTALL}, then run the full level again."
# A line of Claude Code's output that starts with the field `name` after its mark and spaces:
# Claude Code 2.1.339 wrote "name: Invalid input: expected string, received number" there
# (2026-12-08). The words after the field are Claude Code's to change, so the case reads the field
# alone. A warning that names `skills/<name>/SKILL.md` inside its line does not count.
NAMES_THE_FIELD = re.compile(r"^\W*name\b", re.MULTILINE)
# What `claude plugin validate` reads of the checkout: the manifests, and what the plugin ships.
PLUGIN_PARTS = (".claude-plugin", "skills", "agents", "hooks", "README.md", "CLAUDE.md")
# validate took about 1.1 s on 2026-12-08 (Claude Code 2.1.339); this is a guess with room.
TIME_LIMIT = 120
DROPPED = frozenset(("CLAUDE_CONFIG_DIR", "NO_PROXY"))
CLOSED = (
    "ANTHROPIC_BASE_URL",
    "HTTPS_PROXY",
    "HTTP_PROXY",
    "https_proxy",
    "http_proxy",
)


def claude_program(home: Path, path: str) -> str:
    """Claude Code's program in `home`'s native place, else `claude` on `path`, else the fault of
    the machine."""
    native = home / ".local" / "bin" / "claude"
    if native.is_file() and os.access(native, os.X_OK):
        return str(native)
    found = shutil.which("claude", path=path)
    if found is None:
        pytest.fail(MISSING)
    return found


def closed_environment(home: Path) -> dict[str, str]:
    """The test entry's environment with `home` as the home folder, no key or token, no folder of
    Claude Code's outside `home`, no proxy but the four of `CLOSED`, and the model address and
    those proxies at a closed port."""
    kept = {
        name: value
        for name, value in os.environ.items()
        if name not in DROPPED
        and not name.lower().endswith("_proxy")
        and not secret_name(name)
    }
    return (
        kept
        | dict.fromkeys(CLOSED, CLOSED_PORT)
        | {
            "HOME": str(home),
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        }
    )


def run_claude(
    claude: str, arguments: list[str], env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [claude, *arguments],
        env=env,
        cwd=env["HOME"],
        capture_output=True,
        text=True,
        timeout=TIME_LIMIT,
        check=False,
    )


def started_version(claude: str, env: dict[str, str]) -> str:
    """What `claude --version` prints under `env`; fail as a fault of the machine, with the
    install line, when the program can not start there."""
    try:
        done = run_claude(claude, ["--version"], env)
    except OSError as error:
        why, output = str(error), ""
    else:
        output = (done.stdout + done.stderr).strip()
        if done.returncode == 0:
            return output
        why = f"`claude --version` exited with {done.returncode}"
    pytest.fail(
        f"Claude Code at {claude} can not start under the test's home folder: {why}.\n"
        f"Run {INSTALL}, which puts Claude Code itself at ~/.local/bin/claude, then run the "
        f"full level again.\n{output}"
    )


def validate(claude: str, plugin: Path, env: dict[str, str]) -> str:
    """Run Claude Code's check on `plugin` and give its output; fail with the program, its
    version and the whole output when the check exits with anything but 0. A program that can not
    start fails before the check, as a fault of the machine (`started_version`)."""
    version = started_version(claude, env)
    done = run_claude(claude, ["plugin", "validate", str(plugin)], env)
    output = done.stdout + done.stderr
    if done.returncode != 0:
        pytest.fail(
            f"Claude Code refused the plugin at {plugin}: exit {done.returncode}.\n"
            f"Program: {claude}, version {version}\n"
            f"{output}"
        )
    return output


def fake_program(folder: Path, script: str, mode: int = 0o755) -> str:
    """A program `claude` in `folder` that runs `script` with `/bin/sh`, with the file's `mode`."""
    program = folder / "fake-bin" / "claude"
    program.parent.mkdir()
    program.write_text(f"#!/bin/sh\n{script}", encoding="utf-8")
    program.chmod(mode)
    return str(program)


@pytest.fixture
def case_home(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    home.mkdir()
    return home


@pytest.fixture
def claude() -> str:
    return claude_program(
        Path(pwd.getpwuid(os.getuid()).pw_dir), os.environ.get("PATH", "")
    )


def test_claude_code_passes_the_plugin_of_the_checkout(
    claude: str, case_home: Path
) -> None:
    output = validate(claude, CHECKOUT, closed_environment(case_home))

    assert "Validation passed" in output


def test_a_broken_manifest_fails_with_claude_codes_own_words(
    claude: str, case_home: Path, tmp_path: Path
) -> None:
    copy = tmp_path / "copy"
    for part in PLUGIN_PARTS:
        source = CHECKOUT / part
        if source.is_dir():
            shutil.copytree(source, copy / part)
        else:
            copy.mkdir(exist_ok=True)
            shutil.copy2(source, copy / part)
    manifest = copy / ".claude-plugin" / "plugin.json"
    fields = json.loads(manifest.read_text())
    fields["name"] = 5
    manifest.write_text(json.dumps(fields, indent=2))

    with pytest.raises(pytest.fail.Exception) as failure:
        validate(claude, copy, closed_environment(case_home))

    header, program, output = str(failure.value).split("\n", 2)
    assert header == f"Claude Code refused the plugin at {copy}: exit 1."
    assert program.startswith(f"Program: {claude}, version ")
    assert NAMES_THE_FIELD.search(output)


def test_the_field_is_read_whatever_the_words_after_it(
    case_home: Path, tmp_path: Path
) -> None:
    mark = "\N{HEAVY RIGHT-POINTING ANGLE QUOTATION MARK ORNAMENT}"
    warning = f"  {mark} root: use skills/<name>/SKILL.md"
    error = f"  {mark} name: Expected a string, got 5"
    claude = fake_program(
        tmp_path,
        'if [ "$1" = --version ]; then echo "9.9.9 (Claude Code)"; exit 0; fi\n'
        f"echo '{warning}'\necho '{error}'\nexit 1\n",
    )

    with pytest.raises(pytest.fail.Exception) as failure:
        validate(claude, CHECKOUT, closed_environment(case_home))

    header, _, output = str(failure.value).split("\n", 2)
    assert header == f"Claude Code refused the plugin at {CHECKOUT}: exit 1."
    assert NAMES_THE_FIELD.search(output)
    assert not NAMES_THE_FIELD.search(warning)


@pytest.mark.parametrize(
    ("script", "mode"),
    [
        pytest.param(
            "echo 'gateway: no such file' >&2\nexit 126\n", 0o755, id="exits-126"
        ),
        pytest.param("exit 0\n", 0o644, id="not-executable"),
    ],
)
def test_a_claude_code_that_can_not_start_is_a_fault_of_the_machine(
    case_home: Path, tmp_path: Path, script: str, mode: int
) -> None:
    claude = fake_program(tmp_path, script, mode)

    with pytest.raises(pytest.fail.Exception) as failure:
        validate(claude, CHECKOUT, closed_environment(case_home))

    message = str(failure.value)
    assert message.startswith(
        f"Claude Code at {claude} can not start under the test's home folder: "
    )
    assert INSTALL in message
    assert "refused the plugin" not in message


def test_the_check_runs_with_no_login_and_no_way_out(
    claude: str, case_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "a-key-the-check-must-not-see")
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "a-token-the-check-must-not-see")
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(case_home.parent / "elsewhere"))
    monkeypatch.setenv("NO_PROXY", "*")
    monkeypatch.setenv("all_proxy", "http://proxy.invalid:3128")
    before = dict(os.environ)

    env = closed_environment(case_home)
    assert not (case_home / ".claude").exists()
    validate(claude, CHECKOUT, env)

    assert not any(secret_name(name) for name in env)
    assert {name for name in env if name.lower().endswith("_proxy")} == {
        "HTTPS_PROXY",
        "HTTP_PROXY",
        "https_proxy",
        "http_proxy",
    }
    assert {env[name] for name in CLOSED} == {CLOSED_PORT}
    assert env["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] == "1"
    assert "CLAUDE_CONFIG_DIR" not in env
    assert env["HOME"] == str(case_home)
    assert not (case_home.parent / "elsewhere").exists()
    assert dict(os.environ) == before


def test_a_machine_with_no_claude_code_is_a_fault_of_the_machine(
    tmp_path: Path,
) -> None:
    empty_home = tmp_path / "empty-home"
    empty_home.mkdir()

    with pytest.raises(pytest.fail.Exception) as failure:
        claude_program(empty_home, "")

    assert str(failure.value) == MISSING
