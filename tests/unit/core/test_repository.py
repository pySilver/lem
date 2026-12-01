"""The repository's own rules that core holds: the package's version is the plugin's, the
marketplace clones the release's tag over HTTPS, one
hatchling builds and checks it, a new worktree's setup installs the suite and ESLint, CI starts by
hand only, the shadow CI runs the landing's command on each pull request, no workflow starts on a
push, and no command leaves bytecode in the checkout."""

import importlib.metadata
import json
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


def triggers(workflow: Path) -> list[str]:
    """The events that start a workflow, in the form `on:` names them: one, a list or a map.
    The keys are read as written: PyYAML's YAML 1.1 constructor reads `on` as a boolean."""
    composed = yaml.compose(workflow.read_text(encoding="utf-8"))
    assert isinstance(composed, yaml.MappingNode), workflow
    (events,) = [value for key, value in composed.value if key.value == "on"]
    if isinstance(events, yaml.ScalarNode):
        return [events.value]
    if isinstance(events, yaml.SequenceNode):
        return [event.value for event in events.value]
    assert isinstance(events, yaml.MappingNode), workflow
    return [key.value for key, _ in events.value]


def test_ci_starts_by_hand_only() -> None:
    assert triggers(WORKFLOWS / "ci.yml") == ["workflow_dispatch"]


def test_the_shadow_ci_runs_the_landings_command_on_each_pull_request_and_by_hand() -> (
    None
):
    # The owner's word of 2026-12-01: "Shadow CI now, as a measure only". GitHub runs the
    # command the Mac runs for a landing, so that the two runs of one change compare.
    workflow = WORKFLOWS / "shadow-ci.yml"
    assert triggers(workflow) == ["pull_request", "workflow_dispatch"]
    commands = tomllib.loads((ROOT / ".lem" / "settings.toml").read_text())["checks"][
        "commands"
    ]
    text = workflow.read_text(encoding="utf-8")
    assert commands
    assert [command for command in commands if command not in text] == []


def test_no_workflow_starts_on_a_push() -> None:
    found = {workflow.name: triggers(workflow) for workflow in WORKFLOWS.iterdir()}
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
