"""The repository's own rules that core holds: the package's version is the plugin's, the
marketplace clones the release's tag over HTTPS, one
hatchling builds and checks it, a new worktree's setup installs the suite and ESLint, CI starts by
hand only, the shadow CI runs the landing's command on each pull request and installs Claude Code
at the journeys' pin before it, no workflow subscribes to the push event, and no command leaves
bytecode in the checkout."""

import importlib.metadata
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

from lem.kernel import release

ROOT = Path(__file__).resolve().parents[3]
BIN = Path(sys.executable).parent
WORKFLOWS = ROOT / ".github" / "workflows"


def test_the_package_and_the_running_release_are_the_plugins_version() -> None:
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())[
        "version"
    ]
    assert importlib.metadata.version("lem") == plugin
    assert release.running() == plugin


def test_the_marketplace_clones_the_release_tag_over_https() -> None:
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())[
        "version"
    ]
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    (entry,) = [p for p in marketplace["plugins"] if p["name"] == "lem"]
    source = entry["source"]
    assert source["source"] == "url"
    assert source["url"].startswith("https://")
    assert source["url"].endswith(".git")
    assert source["ref"] == f"v{plugin}"
    assert entry["version"] == plugin


def test_the_build_backend_and_the_dev_tools_name_one_hatchling() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    backend = [
        r for r in project["build-system"]["requires"] if r.startswith("hatchling")
    ]
    tools = [
        r for r in project["dependency-groups"]["dev"] if r.startswith("hatchling")
    ]
    assert backend == tools
    assert len(backend) == 1
    assert "==" in backend[0]


def test_a_new_worktrees_setup_installs_the_suite_and_eslint() -> None:
    # The ESLint gate of the full and the landing levels needs node_modules in the task's
    # worktree, so the setup Lem runs there installs it after the .venv (tests/gates.py, the
    # ESLint gate).
    settings = tomllib.loads((ROOT / ".lem" / "settings.toml").read_text())
    assert settings["checks"]["setup"] == ["uv sync --locked", "npm ci"]


# The kinds of `pull_request` that start a workflow when it names none: a pull request opened or
# opened again, and a push to it.
PULL_REQUEST_KINDS = {"opened", "synchronize", "reopened"}


def loaded(workflow: Path) -> dict[object, object]:
    found = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    assert isinstance(found, dict), workflow
    return found


def starts(workflow: Path) -> dict[str, object]:
    """Each event that starts a workflow, with what `on:` gives it (None for nothing), in each
    form `on:` takes: one name, a list or a map. PyYAML's YAML 1.1 constructor reads the key `on`
    as the boolean true."""
    found = loaded(workflow)
    events = found.get(True, found.get("on"))
    if isinstance(events, str):
        return {events: None}
    if isinstance(events, list):
        return dict.fromkeys(map(str, events))
    assert isinstance(events, dict), workflow
    return {str(event): given for event, given in events.items()}


def runs(workflow: Path) -> list[str]:
    """The `run` text of each step of each job, as the runner reads it."""
    jobs = loaded(workflow)["jobs"]
    assert isinstance(jobs, dict), workflow
    return [
        step["run"]
        for job in jobs.values()
        for step in job["steps"]
        if isinstance(step.get("run"), str)
    ]


def workflows() -> list[Path]:
    return sorted(
        path for path in WORKFLOWS.iterdir() if path.suffix in {".yml", ".yaml"}
    )


def test_ci_starts_by_hand_only() -> None:
    assert list(starts(WORKFLOWS / "ci.yml")) == ["workflow_dispatch"]


def test_the_shadow_ci_runs_the_landings_command_on_each_pull_request_and_by_hand() -> (
    None
):
    # The owner's word of 2026-12-01: "Shadow CI now, as a measure only". GitHub runs the
    # command the Mac runs for a landing on each pull request and each push to it, so that the
    # two runs of one change compare.
    workflow = WORKFLOWS / "shadow-ci.yml"
    events = starts(workflow)
    assert list(events) == ["pull_request", "workflow_dispatch"]
    given = events["pull_request"] or {}
    assert isinstance(given, dict), given
    assert set(given.get("types", PULL_REQUEST_KINDS)) >= PULL_REQUEST_KINDS, given
    commands = tomllib.loads((ROOT / ".lem" / "settings.toml").read_text())["checks"][
        "commands"
    ]
    steps = runs(workflow)
    assert commands
    assert [
        command for command in commands if not any(command in run for run in steps)
    ] == []


def test_the_shadow_ci_installs_plannotator_from_a_file_and_pipes_no_curl() -> None:
    # Plannotator's install script ends before bash reads the whole pipe: curl into bash then
    # fails with 56 under the runner's pipefail although the install worked, as on each run of
    # Shadow CI from 2026-12-04 to 2026-12-06 (47629856554 among them).
    workflow = WORKFLOWS / "shadow-ci.yml"
    (install,) = [run for run in runs(workflow) if "plannotator.ai/install.sh" in run]
    lines = install.splitlines()
    assert [line for line in lines if "curl" in line and "|" in line] == []
    assert (
        'curl -fsSL -o "$RUNNER_TEMP/plannotator-install.sh" https://plannotator.ai/install.sh'
        in lines
    )
    assert (
        'bash "$RUNNER_TEMP/plannotator-install.sh" --version v0.29.17 --minimal'
        in lines
    )


def test_the_shadow_ci_installs_claude_code_at_the_journeys_pin_before_the_landing() -> (
    None
):
    # The journeys' cases of `claude plugin validate` fail as a fault of the machine on a runner
    # with no Claude Code, as on run 48024851916 of PR 260 (2026-12-08). The pin is the version
    # the notes of those cases name, and the two move in one change.
    notes = (ROOT / "tests" / "journeys" / "test_plugin_validate.py").read_text()
    (pin,) = re.findall(r"Shadow CI installs Claude Code (\d+\.\d+\.\d+) ", notes)
    workflow = WORKFLOWS / "shadow-ci.yml"
    steps = runs(workflow)
    (install,) = [run for run in steps if "claude.ai/install.sh" in run]
    (landing,) = [run for run in steps if "tests --level landing" in run]
    lines = install.splitlines()
    assert [line for line in lines if "curl" in line and "|" in line] == []
    assert f'bash "$RUNNER_TEMP/claude-install.sh" {pin}' in lines
    assert f"grep -qx '{pin} (Claude Code)' \"$RUNNER_TEMP/claude-version\"" in lines
    assert steps.index(install) < steps.index(landing)
    jobs = loaded(workflow)["jobs"]
    assert isinstance(jobs, dict), workflow
    assert [
        step
        for job in jobs.values()
        for step in job["steps"]
        if step.get("run") == install and step.get("continue-on-error")
    ] == []


def test_no_workflow_subscribes_to_the_push_event() -> None:
    # A push to an open pull request starts the shadow CI through `pull_request`.
    found = {workflow.name: list(starts(workflow)) for workflow in workflows()}
    assert [name for name, events in found.items() if "push" in events] == []
    assert found["pages.yml"] == ["workflow_dispatch"]


def test_no_command_leaves_bytecode_in_the_checkout(tmp_path: Path) -> None:
    for command in (["lem", "help"], ["lem-hook"]):
        subprocess.run(
            [BIN / command[0], *command[1:]],
            cwd=tmp_path,
            capture_output=True,
            check=False,
            timeout=60,
        )
    subprocess.run(
        [sys.executable, "-c", "import lem.store.tasks, lem.app.wiring"],
        check=True,
        timeout=60,
    )
    left = sorted(
        str(found.relative_to(ROOT))
        for folder in ("src", "tests")
        for found in (ROOT / folder).rglob("__pycache__")
    )
    assert left == []
