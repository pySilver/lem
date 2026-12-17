"""Codex reads its own manifest (`.codex-plugin/plugin.json`) for the versions, and a plugin of
another version than the app stops no hook and no command (the plan
live-sessions-take-a-new-release-without-a-stop, task 1): only an app behind its plugin says so,
with the app's update command. A task's session whose hooks an update cut off, its plugin folder
or its `lem-hook` gone, refuses each command but the hand-over of its own task (the plan
hooks-hold-after-the-keg-of-the-old-release-is-gone, criteria 1 to 4)."""

import json
import shutil
from typing import TYPE_CHECKING

import msgspec

from fakes.records import MOMENT
from lem import __main__ as entry
from lem.app.sessions import log
from lem.app.sessions.acts import Open
from lem.hooks import main, versions, where
from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

SAID = "the hook's words"
SLUG = "sample"
# The refusal of a task's session whose hooks an update cut off.
GONE = "plugin-gone"
# The agterm pane the session's agent runs in.
PANE = "pane"
# The first step of the hand-over, which the refusal's fix names.
NEXT = f"lem session next {SLUG} --same"
# The commands that answer also there: the root words, the commands of the hand-over of the
# session's own task, an option before its slug too, and the close of the caller's own pane.
HANDING = (
    ["doctor"],
    ["help"],
    ["version"],
    ["uninstall"],
    ["use"],
    ["task", "show", SLUG],
    ["session", "handoff", SLUG],
    ["session", "handoff", SLUG, "--check"],
    ["session", "close", SLUG, "--session", PANE, "--why", "handoff"],
    ["session", "next", SLUG],
    ["session", "next", SLUG, "--same"],
    ["session", "next", "--same", SLUG],
    ["probe", "remove", SLUG],
    ["probe", "remove", "--probe", f"{SLUG}.probe-1", SLUG],
)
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


# Commands of the task's work.
WORK = (
    ["waiting"],
    ["task", "move", SLUG, "building"],
    ["task", "repair", SLUG, "--file", "f", "--why", "w"],
)


def foreign(other: Path) -> tuple[list[str], ...]:
    """The close of another pane, a repeated `--session` too, and a hand-over of another task
    or of another repository `other`."""
    return (
        ["session", "close", SLUG, "--session", "another", "--why", "handoff"],
        ["session", "close", SLUG, "--why", "handoff"],
        [
            "session",
            "close",
            SLUG,
            "--session",
            PANE,
            "--session=another",
            "--why",
            "handoff",
        ],
        ["probe", "remove", "other"],
        ["session", "next", "other", "--same"],
        ["--repo", str(other), "probe", "remove", SLUG],
    )


def project_of(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """The environment of a task session of `sample` in the project `tmp_path/project`, the
    working folder too, with Lem's home in `tmp_path/config`."""
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    return {
        "AGTERM_SESSION_ID": PANE,
        "LEM_TASK": SLUG,
        "CLAUDE_PROJECT_DIR": str(project),
        "XDG_CONFIG_HOME": str(tmp_path / "config"),
    }


def test_each_command_answers_whatever_the_two_versions_until_the_plugin_folder_goes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(paths, "root", lambda: tmp_path / "app")
    session = project_of(tmp_path, monkeypatch)
    other = tmp_path / "other"
    other.mkdir()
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
            **session,
            "LEM_AGENT": agent,
            "LEM_PLUGIN_ROOT": str(plugin.parents[1]),
        }
        for number in ("1", "3"):
            plugin.write_text(json.dumps({"version": number}))
            for words in (*HANDING, *WORK, *foreign(other)):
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
        shutil.rmtree(plugin.parents[1])
        assert_cut_off(env, str(plugin.parents[1]))
        assert entry.refusal(["waiting"], {**env, "LEM_TASK": ""}) is None


def test_the_handoff_after_an_update_has_a_part_for_constraints(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    env = {
        **project_of(tmp_path, monkeypatch),
        "LEM_PLUGIN_ROOT": str(tmp_path / "gone"),
    }
    refused = entry.refusal(["waiting"], env)
    assert refused is not None
    assert refused.refusal is not None
    assert refused.refusal.code == GONE
    assert "## Constraints" in refused.refusal.fix


def test_the_old_session_closes_no_other_pane_and_hands_over_no_other_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Once the plugin folder is gone, the old session closes only its own pane and hands
    over only its own task in its own repository: so it can never close the fresh session."""
    other = tmp_path / "other"
    other.mkdir()
    keg = str(tmp_path / "keg" / "0.4.32")
    env = {**project_of(tmp_path, monkeypatch), "LEM_PLUGIN_ROOT": keg}
    for words in foreign(other):
        assert_refused(words, env, keg)
    own = ["session", "close", SLUG, "--session", PANE, "--why", "handoff"]
    assert entry.refusal(own, env) is None


def test_a_codex_task_session_whose_lem_hook_is_gone_refuses_its_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, plugin = folders(tmp_path, "2.0")
    hook = tmp_path / "keg" / "lem-hook"
    env = {
        **project_of(tmp_path, monkeypatch),
        "LEM_AGENT": "codex",
        "LEM_PLUGIN_ROOT": str(plugin),
        "LEM_HOOK_BIN": str(hook),
    }
    assert_cut_off(env, str(hook))
    hook.parent.mkdir()
    hook.write_text("#!/bin/sh\n")
    hook.chmod(0o755)
    assert entry.refusal(["waiting"], env) is None


def test_a_reloaded_plugin_folder_that_is_gone_cuts_off_a_session_whose_start_folder_stands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The session started on a plugin that stands, and the record in Lem's home names the
    folder a later load wrote, which an update removed: its hooks run from that folder."""
    _, plugin = folders(tmp_path, "2.0")
    gone = tmp_path / "keg" / "0.4.34"
    env = {
        **project_of(tmp_path, monkeypatch),
        "LEM_PLUGIN_ROOT": str(plugin),
        "CLAUDE_CODE_SESSION_ID": "a1b2c3",
    }
    tries = tmp_path / "config" / "lem" / "reloads"
    tries.mkdir(parents=True)
    record = {"session": "a1b2c3", "status": "loaded", "root": str(gone)}
    (tries / "a1b2c3.json").write_text(json.dumps(record))
    assert_cut_off(env, str(gone))
    record["root"] = str(plugin)
    (tries / "a1b2c3.json").write_text(json.dumps(record))
    assert entry.refusal(["waiting"], env) is None


def test_a_session_that_handed_its_task_over_gets_no_steps_and_closes_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Lem opened this pane for the task, then a newer session that carries the task now:
    every command of the task refuses with the carrier and the close of this pane once the
    owner has left it, and no step of the hand-over, so that it never writes over the newer
    session's `handoff.md`; the close of its own pane answers."""
    env = {
        **project_of(tmp_path, monkeypatch),
        "LEM_PLUGIN_ROOT": str(tmp_path / "keg" / "0.4.32"),
    }
    folder = tmp_path / "project" / where.STATE / "tasks" / SLUG
    folder.mkdir(parents=True)
    opens = (
        Open(at=MOMENT, session=PANE, name=SLUG, phase="build", why="new"),
        Open(at=MOMENT, session="NEWER", name=SLUG, phase="build", why="update"),
    )
    lines = b"".join(msgspec.json.encode(act) + b"\n" for act in opens)
    (folder / log.ACTS).write_bytes(lines)
    close = f"lem session close {SLUG} --session {PANE} --why handoff --when-unselected"
    for words in (["waiting"], ["session", "next", SLUG, "--same"]):
        refused = entry.refusal(words, env)
        assert refused is not None, words
        assert refused.refusal is not None
        assert refused.refusal.code == GONE, words
        assert "NEWER" in refused.refusal.why
        assert close in refused.refusal.fix
        assert "lem session next" not in refused.refusal.fix
    own = ["session", "close", SLUG, "--session", PANE, "--why", "handoff"]
    assert entry.refusal(own, env) is None


def assert_cut_off(env: dict[str, str], gone: str) -> None:
    """In the session of `env`, whose `gone` an update removed, each command of the task's
    work refuses, and each command of the hand-over answers."""
    for words in HANDING:
        assert entry.refusal(words, env) is None, words
    for words in WORK:
        assert_refused(words, env, gone)


def assert_refused(words: list[str], env: dict[str, str], gone: str) -> None:
    """The command `words` refuses in the session of `env`, whose `gone` an update removed,
    with the cause, that the task's work is kept, and the hand-over."""
    refused = entry.refusal(words, env)
    assert refused is not None, words
    assert refused.refusal is not None
    assert refused.refusal.code == GONE, words
    assert gone in refused.refusal.why
    assert "kept" in refused.refusal.why
    assert NEXT in refused.refusal.fix
