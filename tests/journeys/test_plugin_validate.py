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
browser level (`tests/browser/conftest.py`).
"""

import json
import os
import pwd
import shutil
import subprocess
from pathlib import Path

import pytest

from levels import secret_name

CHECKOUT = Path(__file__).resolve().parents[2]
CLOSED_PORT = "http://127.0.0.1:9"
MISSING = (
    "Claude Code is missing. Run curl -fsSL https://claude.ai/install.sh | bash, "
    "then run the full level again."
)
BROKEN_NAME = "name: Invalid input: expected string, received number"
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


def validate(claude: str, plugin: Path, env: dict[str, str]) -> str:
    """Run Claude Code's check on `plugin` and give its output; fail with the program, its
    version and the whole output when the check exits with anything but 0."""
    done = run_claude(claude, ["plugin", "validate", str(plugin)], env)
    output = done.stdout + done.stderr
    if done.returncode != 0:
        version = run_claude(claude, ["--version"], env)
        pytest.fail(
            f"Claude Code refused the plugin at {plugin}: exit {done.returncode}.\n"
            f"Program: {claude}, version {(version.stdout + version.stderr).strip()}\n"
            f"{output}"
        )
    return output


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

    message = str(failure.value)
    assert "exit 1." in message
    assert BROKEN_NAME in message
    assert f"Program: {claude}, version " in message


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
