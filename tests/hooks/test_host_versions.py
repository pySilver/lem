"""Codex reads its own manifest (`.codex-plugin/plugin.json`) for the versions, and a plugin of
another version than the app stops no hook and no command (the plan
live-sessions-take-a-new-release-without-a-stop, task 1): only an app behind its plugin says so,
with the app's update command."""

import json
from typing import TYPE_CHECKING

from lem import __main__ as entry
from lem.hooks import main, versions
from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

SAID = "the hook's words"
# The Codex repair of a plugin behind the app, which no line says any more.
CODEX_UPDATE = "codex plugin marketplace remove lem && codex plugin marketplace add"


def folders(tmp_path: Path, codex_plugin: str) -> tuple[Path, Path]:
    """The app's folder and the plugin's, each with both manifests: the app's of 2.0, the
    plugin's Codex manifest of `codex_plugin` and its Claude Code manifest of 2.0."""
    app, plugin = tmp_path / "app", tmp_path / "plugin"
    for folder in (app, plugin):
        for host in (".codex-plugin", ".claude-plugin"):
            path = folder / host / "plugin.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            codex = folder == plugin and host == ".codex-plugin"
            path.write_text(json.dumps({"version": codex_plugin if codex else "2.0"}))
    return app, plugin


def test_a_codex_plugin_of_another_version_stops_no_hook_and_only_an_older_app_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, plugin = folders(tmp_path, "1.0")
    monkeypatch.setattr(versions, "app_root", lambda: str(app))
    monkeypatch.setattr(paths, "root", lambda: app)
    env = {
        "LEM_AGENT": "codex",
        "PLUGIN_ROOT": str(plugin),
        "LEM_PLUGIN_ROOT": str(plugin),
    }
    older = main.run("session-start", env)
    assert CODEX_UPDATE not in older
    assert versions.APP_UPDATE not in older
    assert entry.refusal(["waiting"], env) is None
    calls: list[str] = []

    def recorder(selector: str) -> object:
        def answer(environ: object, behind: str | None) -> str:
            calls.append(selector)
            return SAID

        return answer

    folders(tmp_path, "3.0")
    newer = main.run("session-start", env)
    assert versions.APP_UPDATE in newer
    assert CODEX_UPDATE not in newer
    assert "claude plugin update" not in newer
    assert entry.refusal(["waiting"], env) is None
    for selector, module in main.SELECTORS:
        monkeypatch.setattr(f"{module}.answer", recorder(selector))
    for codex_plugin in ("1.0", "3.0"):
        folders(tmp_path, codex_plugin)
        calls.clear()
        for selector, _ in main.SELECTORS:
            assert main.run(selector, env) == SAID, (codex_plugin, selector)
        assert calls == [selector for selector, _ in main.SELECTORS]


def test_each_command_answers_whatever_the_two_versions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(paths, "root", lambda: tmp_path / "app")
    for agent, manifest in (
        ("claude", versions.MANIFEST),
        ("codex", versions.CODEX_MANIFEST),
    ):
        app = tmp_path / "app" / versions.MANIFEST
        plugin = tmp_path / agent / manifest
        app.parent.mkdir(parents=True, exist_ok=True)
        plugin.parent.mkdir(parents=True, exist_ok=True)
        app.write_text(json.dumps({"version": "2"}))
        env = {
            "LEM_AGENT": agent,
            "LEM_PLUGIN_ROOT": str(plugin.parents[1]),
            "AGTERM_SESSION_ID": "pane",
        }
        for number in ("1", "3"):
            plugin.write_text(json.dumps({"version": number}))
            for words in (
                ["doctor"],
                ["help"],
                ["version"],
                ["uninstall"],
                ["session", "next", "sample", "--update"],
                ["task", "show", "sample"],
                ["session", "handoff", "sample"],
                ["session", "close", "sample", "--session", "pane"],
                ["waiting"],
                ["session", "next", "sample"],
                ["session", "close", "sample", "--session", "another"],
            ):
                assert entry.refusal(words, env) is None, (agent, number, words)
        newer = versions.behind(
            str(plugin.parents[1]), str(app.parents[1]), agent=agent
        )
        assert newer and versions.APP_UPDATE in newer
        plugin.write_text("{")
        damaged = versions.behind(
            str(plugin.parents[1]), str(app.parents[1]), agent=agent
        )
        assert damaged and str(plugin) in damaged
