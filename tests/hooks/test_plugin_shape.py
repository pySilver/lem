"""Both hosts discover the same named Lem skills. Claude also loads the shipped agents."""

import json
from typing import TYPE_CHECKING

import frontmatter

from hooks.claude_code import ROOT, files_of, hooked, stand_in, started

if TYPE_CHECKING:
    from pathlib import Path


def test_the_skill_and_agent_names_are_local_to_lem() -> None:
    for source in sorted((ROOT / "skills").glob("*/SKILL.md")) + sorted(
        (ROOT / "agents").glob("*.md")
    ):
        name = source.parent.name if source.name == "SKILL.md" else source.stem
        metadata = frontmatter.loads(source.read_text()).metadata
        assert metadata["name"] == name
        assert name == "lem" or name.startswith("lem-")
        assert metadata["description"] and isinstance(metadata["description"], str)
    for folder in ("commands", "servers", "output-styles"):
        assert not (ROOT / folder).exists()


def test_codex_registers_each_supported_hook_once() -> None:
    spec = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
    manifest = json.loads((ROOT / spec["hooks"]).read_text())
    actual = [
        (event, group.get("matcher"), hook["command"], hook["timeout"])
        for event, groups in manifest["hooks"].items()
        for group in groups
        for hook in group["hooks"]
    ]
    selectors = (
        ("SessionStart", "startup|resume|clear|compact|fork", "session-start", 5),
        ("SessionStart", "startup|resume", "serve", 5),
        ("UserPromptSubmit", None, "corrections", 10),
        ("PreToolUse", "^(Bash|apply_patch)$", "reach", 5),
    )
    assert set(actual) == {
        (
            event,
            matcher,
            f'LEM_AGENT=codex /bin/sh "$PLUGIN_ROOT/hooks/run" {name}',
            seconds,
        )
        for event, matcher, name, seconds in selectors
    }
    assert len(actual) == len(selectors)


def test_the_codex_plugin_brings_lems_skills_and_hooks_and_no_server() -> None:
    """Lem's lines reach a Codex lead as agterm mail, which the mailbox recipe queues into its
    thread (criterion 6): the plugin brings no server of its own and no hook beyond Lem's
    four, and its local marketplace installs it from this folder."""
    spec = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
    assert set(spec) == {
        "name",
        "version",
        "description",
        "author",
        "repository",
        "license",
        "skills",
        "hooks",
    }
    assert (spec["name"], spec["skills"], spec["hooks"]) == (
        "lem",
        "./skills/",
        "./hooks/codex.json",
    )
    assert (ROOT / spec["skills"] / "lem" / "SKILL.md").is_file()
    market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
    (entry,) = market["plugins"]
    assert (entry["name"], entry["source"]) == (
        "lem",
        {"source": "local", "path": "./"},
    )


def test_outside_a_lem_repo_the_start_only_exports_the_loaded_root(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    env_file = tmp_path / "env"
    hook, calls = stand_in(tmp_path / "test")
    env = {
        "LEM_HOOK_BIN": str(hook),
        "CLAUDE_ENV_FILE": str(env_file),
        "CLAUDE_PROJECT_DIR": str(repo),
        "PATH": f"{hook.parent}:/usr/bin:/bin",
    }
    for selector in ("session-start", "serve"):
        result = hooked(selector, started(repo), **env)
        assert (result.returncode, result.stdout, result.stderr) == (0, b"", b"")
    assert env_file.read_text().splitlines() == [f"export LEM_PLUGIN_ROOT='{ROOT}'"]
    assert files_of(repo) == {}
    assert not calls.exists()
