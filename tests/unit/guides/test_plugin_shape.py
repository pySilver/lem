"""The plugin's parts as Claude Code loads them: each skill and agent carries Lem's name in a head
that reads, and the plugin brings no part beside its skills, agents and hooks (no command, no
server, no output style), so that none meets a developer's own."""

import json
from pathlib import Path

import frontmatter

ROOT = Path(__file__).resolve().parents[3]
# The parts Claude Code loads from a plugin beside its skills, agents and hooks: by a folder or
# a file at the plugin's root, or by a key of its manifest.
OTHER_FOLDERS = ("commands", "output-styles")
OTHER_FILES = (".mcp.json", ".lsp.json")
OTHER_KEYS = ("commands", "mcpServers", "outputStyles", "lspServers")


def test_each_skill_and_agent_carries_lems_name_and_the_plugin_brings_nothing_else() -> (
    None
):
    heads = sorted((ROOT / "skills").glob("*/SKILL.md")) + sorted(
        (ROOT / "agents").glob("*.md")
    )
    assert heads
    for source in heads:
        name = source.parent.name if source.name == "SKILL.md" else source.stem
        metadata = frontmatter.loads(source.read_text(encoding="utf-8")).metadata
        assert metadata.get("name") == name, source
        assert name == "lem" or name.startswith("lem-"), source
        description = metadata.get("description")
        assert isinstance(description, str), source
        assert description.strip(), source
    assert [part for part in OTHER_FOLDERS if (ROOT / part).exists()] == []
    assert [part for part in OTHER_FILES if (ROOT / part).exists()] == []
    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    assert [key for key in OTHER_KEYS if key in manifest] == []
