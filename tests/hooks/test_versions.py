"""The plugin and the app of two versions: every hook but `session-start` does nothing, and
`session-start` says the one line that names the half behind, records no session, and gives no
task's context (`main.run`, `versions.behind`).

Each case writes the two manifests in `tmp_path`; the cases of `main.run` stand in
`versions.app_root` for the app's folder, and the cases of `versions.behind` name both folders.
Each line is written out whole, with the case's paths, so that a line that names the wrong half
goes red."""

import json
from typing import TYPE_CHECKING

import pytest

from hooks.claude_code import SLUG, started, workspace
from lem.hooks import main, raw, versions
from lem.store import sessions

if TYPE_CHECKING:
    from pathlib import Path

SAID = "the hook's words"


def manifests(tmp_path: Path, plugin: str, app: str) -> tuple[Path, Path]:
    """The plugin's folder and the app's, each with its manifest of the text given."""
    folders = (tmp_path / "plugin", tmp_path / "app")
    for folder, text in zip(folders, (plugin, app), strict=True):
        (folder / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (folder / ".claude-plugin" / "plugin.json").write_text(text)
    return folders


def version(number: str) -> str:
    """A manifest of the version `number`."""
    return json.dumps({"name": "lem", "version": number})


def plugin_behind(plugin: Path) -> str:
    """The line of a plugin 0.4.1 at `plugin` under an app 0.4.2."""
    return (
        f"lem: Lem's plugin 0.4.1 ({plugin}) is behind Lem's app 0.4.2; the owner runs "
        "`claude plugin update lem@lem` and starts the session again"
    )


def test_on_two_versions_only_session_start_runs_and_it_gets_the_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plugin, app = manifests(tmp_path, version("0.4.1"), version("0.4.2"))
    monkeypatch.setattr(versions, "app_root", lambda: str(app))
    calls: list[tuple[str, str | None]] = []

    def recorder(selector: str) -> object:
        def answer(environ: object, behind: str | None) -> str:
            calls.append((selector, behind))
            return SAID

        return answer

    for selector, module in main.SELECTORS:
        monkeypatch.setattr(f"{module}.answer", recorder(selector))
    environ = {"CLAUDE_PLUGIN_ROOT": str(plugin)}
    said = {selector: main.run(selector, environ) for selector, _ in main.SELECTORS}
    assert calls == [("session-start", plugin_behind(plugin))]
    assert said == {
        selector: SAID if selector == "session-start" else ""
        for selector, _ in main.SELECTORS
    }
    calls.clear()
    manifests(tmp_path, version("0.4.2"), version("0.4.2"))
    for selector, _ in main.SELECTORS:
        assert main.run(selector, environ) == SAID
    assert calls == [(selector, None) for selector, _ in main.SELECTORS]


def test_on_two_versions_the_real_session_start_says_the_line_and_records_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plugin, app = manifests(tmp_path, version("0.4.1"), version("0.4.2"))
    monkeypatch.setattr(versions, "app_root", lambda: str(app))
    folder = workspace(tmp_path / "repo")
    event = json.loads(started(tmp_path / "repo"))
    monkeypatch.setattr(raw, "event", lambda: event)
    environ = {
        "CLAUDE_PLUGIN_ROOT": str(plugin),
        "CLAUDE_ENV_FILE": str(tmp_path / "env"),
        "LEM_TASK": SLUG,
        "PATH": "/usr/bin:/bin",
    }
    said = main.run("session-start", environ)
    assert said.endswith("\n")
    assert json.loads(said) == {"systemMessage": plugin_behind(plugin)}
    assert not (folder / sessions.SESSIONS).exists()
    manifests(tmp_path, version("0.4.2"), version("0.4.2"))
    assert main.run("session-start", environ) == ""
    lines = (folder / sessions.SESSIONS).read_text().splitlines()
    kept = [json.loads(line)["claude"] for line in lines if line]
    assert kept == [event["session_id"]]


@pytest.mark.parametrize(
    ("plugin_version", "app_version", "line"),
    [
        pytest.param(
            "0.4.1",
            "0.4.2",
            "lem: Lem's plugin 0.4.1 ({plugin}) is behind Lem's app 0.4.2; the owner runs "
            "`claude plugin update lem@lem` and starts the session again",
            id="older-plugin",
        ),
        pytest.param(
            "0.4.2",
            "0.4.1",
            "lem: Lem's app 0.4.1 ({app}) is behind Lem's plugin 0.4.2; the owner runs "
            "`brew upgrade pySilver/tap/lem` and starts the session again",
            id="older-app",
        ),
        pytest.param("0.4.2", "0.4.2", None, id="one-version"),
    ],
)
def test_the_line_names_the_half_behind_with_its_update(
    tmp_path: Path, plugin_version: str, app_version: str, line: str | None
) -> None:
    plugin, app = manifests(tmp_path, version(plugin_version), version(app_version))
    expected = line.format(plugin=plugin, app=app) if line else None
    assert versions.behind(str(plugin), str(app)) == expected


@pytest.mark.parametrize(
    ("damaged", "half", "fix"),
    [
        pytest.param(
            "plugin", "the plugin's manifest", "Lem's plugin again", id="plugin"
        ),
        pytest.param("app", "the app's manifest", "Lem again", id="app"),
    ],
)
def test_a_manifest_that_does_not_read_names_its_half_and_the_install_again(
    tmp_path: Path, damaged: str, half: str, fix: str
) -> None:
    texts = {"plugin": version("0.4.2"), "app": version("0.4.2"), damaged: "{"}
    plugin, app = manifests(tmp_path, texts["plugin"], texts["app"])
    line = versions.behind(str(plugin), str(app))
    assert line is not None
    assert line.startswith("lem: Lem cannot tell")
    assert f"{half} is unreadable" in line
    assert line.endswith(f"the owner installs {fix} and starts the session again")
