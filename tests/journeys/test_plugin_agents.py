"""Claude Code's own `claude plugin validate` passes on the checkout's plugin and lists the
persona agent of the panel beside the builder, and the description of each says that a person
does not call it.

`claude plugin validate --json` gives the plugin's agents in `provides.agents` by name only
(Claude Code 2.1.345), so the case reads each description from the front matter of the agent's
own file.

The program is Claude Code itself at `~/.local/bin/claude` of the user's home as `pwd` gives it,
the native installer's place, and only then `claude` on the `PATH`, since a `claude` on the
`PATH` may be a wrapper that reads `$HOME`, which cannot start under the test's home. It runs
under a home folder of the test. A machine with neither, or a program that cannot start there
(`claude --version` before the case), is a fault of the machine with its fix ("A release" in
AGENTS.md), never a plugin that failed.
"""

import json
import os
import pwd
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / ".claude-plugin" / "plugin.json"
INSTALL = "curl -fsSL https://claude.ai/install.sh | bash"
# The agents of the panel's persona and of the builder, by the name the plugin gives them.
AGENTS = ("lem-persona", "lem-builder")
# What the description of each says, as the builder's says it (agents/lem-builder.md).
NOT_CALLED = "It is not an agent a person calls."
# A guess with room: a validate took about a second on 2.1.345 (2026-12-11).
TIME_LIMIT = 120


def claude_program() -> str:
    """Claude Code's program in the user's native place, else `claude` on the `PATH`, else the
    fault of the machine."""
    native = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".local" / "bin" / "claude"
    if native.is_file() and os.access(native, os.X_OK):
        return str(native)
    found = shutil.which("claude", path=os.environ.get("PATH", ""))
    if found is None:
        pytest.fail(
            f"Claude Code is missing. Run {INSTALL}, then run the journeys level again."
        )
    return found


def closed_environment(tmp_path: Path) -> dict[str, str]:
    """A home folder of the test, and no update or other traffic of Claude Code."""
    home = tmp_path / "home"
    home.mkdir()
    return {
        "HOME": str(home),
        "TMPDIR": str(tmp_path),
        "PATH": "/usr/bin:/bin",
        "CLAUDE_CONFIG_DIR": str(home / ".claude"),
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "DISABLE_AUTOUPDATER": "1",
    }


def claude(
    program: str, env: dict[str, str], *argv: str
) -> subprocess.CompletedProcess[str]:
    """Run Claude Code with `argv` in the test's home."""
    return subprocess.run(
        [program, *argv],
        env=env,
        cwd=env["HOME"],
        capture_output=True,
        text=True,
        timeout=TIME_LIMIT,
        check=False,
    )


def description(agent: str) -> str | None:
    """The `description` of the front matter of `agents/AGENT.md`, or None with no such file."""
    path = ROOT / "agents" / f"{agent}.md"
    if not path.is_file():
        return None
    front = path.read_text(encoding="utf-8").split("---\n", 2)[1]
    return yaml.safe_load(front)["description"]


def test_validate_passes_and_lists_the_persona_agent_beside_the_builder_neither_called_by_a_person(
    tmp_path: Path,
) -> None:
    program = claude_program()
    env = closed_environment(tmp_path)
    started = claude(program, env, "--version")
    if started.returncode != 0:
        pytest.fail(
            f"Claude Code at {program} cannot start under the test's home folder: exit "
            f"{started.returncode}. Run {INSTALL}, then run the journeys level again.\n"
            f"{started.stdout}{started.stderr}"
        )
    validated = claude(program, env, "plugin", "validate", "--json", str(MANIFEST))
    assert validated.returncode == 0, (
        started.stdout,
        validated.stdout,
        validated.stderr,
    )
    report = json.loads(validated.stdout)
    assert report["success"] is True, report
    listed = set(report["provides"]["agents"])
    assert {f"lem:{agent}" for agent in AGENTS} - listed == set(), sorted(listed)
    said = {agent: description(agent) for agent in AGENTS}
    assert {
        agent: NOT_CALLED in (text or "") for agent, text in said.items()
    } == dict.fromkeys(AGENTS, True), said
