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
        ("PreToolUse", "^Bash$", "load-fence", 5),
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
