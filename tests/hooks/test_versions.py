"""The plugin and the app of two versions: every hook but `session-start` and `reach` does
nothing, both of those two get the one line that names the half behind, and `session-start` says
it, records no session, and gives no task's context (`main.run`, `versions.behind`).

Each case writes the two manifests in `tmp_path`; the cases of `main.run` stand in
`versions.app_root` for the app's folder, and the cases of `versions.behind` name both folders.
A line is checked by what it must carry, never by its words: the folder of the half behind and
its update command, or the manifest of the damaged half and what its fix installs again, and
neither of the other half, so that a line that names the wrong half goes red."""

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


# The update command of each half, which the line that names it behind carries.
UPDATES = {
    "plugin": "claude plugin update lem@lem",
    "app": "brew upgrade pySilver/tap/lem",
}
# What each half's fix installs again when its manifest does not read, which the line that
# names it damaged carries: the pairing of a half and its fix, held here and not by the app.
INSTALLS = {
    "plugin": "Lem's plugin again",
    "app": "Lem again",
}


def names_behind(line: str | None, half: str, folders: dict[str, Path]) -> None:
    """`line` names `half` behind: its folder and its update command, and neither of the
    other half."""
    assert line is not None
    other = "app" if half == "plugin" else "plugin"
    assert str(folders[half]) in line, line
    assert UPDATES[half] in line, line
    assert str(folders[other]) not in line, line
    assert UPDATES[other] not in line, line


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
    line = versions.behind(str(plugin), str(app))
    names_behind(line, "plugin", {"plugin": plugin, "app": app})
    runs = ("session-start", "reach")
    assert calls == [
        (selector, line) for selector, _ in main.SELECTORS if selector in runs
    ]
    assert said == {
        selector: SAID if selector in runs else "" for selector, _ in main.SELECTORS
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
    line = versions.behind(str(plugin), str(app))
    names_behind(line, "plugin", {"plugin": plugin, "app": app})
    assert json.loads(said) == {"systemMessage": line}
    assert not (folder / sessions.SESSIONS).exists()
    manifests(tmp_path, version("0.4.2"), version("0.4.2"))
    assert main.run("session-start", environ) == ""
    lines = (folder / sessions.SESSIONS).read_text().splitlines()
    kept = [json.loads(line)["claude"] for line in lines if line]
    assert kept == [event["session_id"]]


@pytest.mark.parametrize(
    ("plugin_version", "app_version", "half"),
    [
        pytest.param("0.4.1", "0.4.2", "plugin", id="older-plugin"),
        pytest.param("0.4.2", "0.4.1", "app", id="older-app"),
        pytest.param("0.4.2", "0.4.2", None, id="one-version"),
    ],
)
def test_the_line_names_the_half_behind_with_its_update(
    tmp_path: Path, plugin_version: str, app_version: str, half: str | None
) -> None:
    plugin, app = manifests(tmp_path, version(plugin_version), version(app_version))
    line = versions.behind(str(plugin), str(app))
    if half is None:
        assert line is None
        return
    names_behind(line, half, {"plugin": plugin, "app": app})


@pytest.mark.parametrize(
    ("damaged", "whole"),
    [
        pytest.param("plugin", "app", id="plugin"),
        pytest.param("app", "plugin", id="app"),
    ],
)
def test_a_manifest_that_does_not_read_names_its_half_and_the_install_again(
    tmp_path: Path, damaged: str, whole: str
) -> None:
    texts = {"plugin": version("0.4.2"), "app": version("0.4.2"), damaged: "{"}
    plugin, app = manifests(tmp_path, texts["plugin"], texts["app"])
    folders = {"plugin": plugin, "app": app}
    line = versions.behind(str(plugin), str(app))
    assert line is not None
    assert str(folders[damaged] / versions.MANIFEST) in line, line
    assert str(folders[whole] / versions.MANIFEST) not in line, line
    assert INSTALLS[damaged] in line, line
    assert INSTALLS[whole] not in line, line
