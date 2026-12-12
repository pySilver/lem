"""Codex checks its own manifest before each hook or guarded command."""

import json
from typing import TYPE_CHECKING

from lem import __main__ as entry
from lem.hooks import main, versions

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_a_stale_codex_manifest_stops_hooks_and_names_the_codex_repair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, plugin = tmp_path / "app", tmp_path / "plugin"
    for folder in (app, plugin):
        for host in (".codex-plugin", ".claude-plugin"):
            path = folder / host / "plugin.json"
            path.parent.mkdir(parents=True)
            version = "1.0" if folder == plugin and host == ".codex-plugin" else "2.0"
            path.write_text(json.dumps({"version": version}))
    monkeypatch.setattr(versions, "app_root", lambda: str(app))
    monkeypatch.setattr(entry.paths, "root", lambda: app)
    env = {
        "LEM_AGENT": "codex",
        "PLUGIN_ROOT": str(plugin),
        "LEM_PLUGIN_ROOT": str(plugin),
    }
    said = main.run("session-start", env)
    # Codex installs from the marketplace at the tag it was added with, so the update takes
    # the marketplace again at the app's tag, as the doctor's row of the plugin says.
    update = "codex plugin marketplace remove lem && codex plugin marketplace add"
    assert update in said
    assert "--ref v2.0 && codex plugin add lem@lem" in said
    assert "claude plugin update" not in said
    for selector, _ in main.SELECTORS:
        if selector not in main.RUN_BEHIND:
            assert main.run(selector, env) == ""
    refusal = entry.refusal(["waiting"], env)
    assert refusal and refusal.refusal and refusal.refusal.code == "version"
    assert update in refusal.refusal.why
    assert "--ref v2.0" in refusal.refusal.why


def test_each_repair_and_handoff_command_answers_with_a_version_mismatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(entry.paths, "root", lambda: tmp_path / "app")
    for agent, manifest in (
        ("claude", versions.MANIFEST),
        ("codex", versions.CODEX_MANIFEST),
    ):
        app = tmp_path / "app" / versions.MANIFEST
        plugin = tmp_path / agent / manifest
        for path, number in ((app, "2"), (plugin, "1")):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"version": number}))
        env = {
            "LEM_AGENT": agent,
            "LEM_PLUGIN_ROOT": str(plugin.parents[1]),
            "AGTERM_SESSION_ID": "pane",
        }
        for words in (
            ["doctor"],
            ["help"],
            ["version"],
            ["uninstall"],
            ["session", "next", "sample", "--update"],
            ["task", "show", "sample"],
            ["session", "handoff", "sample"],
            ["session", "close", "sample", "--session", "pane"],
        ):
            assert entry.refusal(words, env) is None, words
        for words in (
            ["waiting"],
            ["session", "next", "sample"],
            ["session", "close", "sample", "--session", "another"],
        ):
            result = entry.refusal(words, env)
            assert result and result.refusal and result.refusal.code == "version"
        plugin.write_text(json.dumps({"version": "3"}))
        newer = versions.behind(
            str(plugin.parents[1]), str(app.parents[1]), agent=agent
        )
        assert newer and versions.APP_UPDATE in newer
        plugin.write_text("{")
        damaged = versions.behind(
            str(plugin.parents[1]), str(app.parents[1]), agent=agent
        )
        assert damaged and str(plugin) in damaged
