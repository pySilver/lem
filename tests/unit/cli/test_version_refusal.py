"""The command `lem` in a session whose plugin and app are two versions: a normal command is
refused with the code `version` before it runs, and the repair and hand-over commands answer
(`lem.__main__.refusal`, `cli/version_guard.py`).

Each case writes the two manifests in `tmp_path`, and stands in `paths.root` for the app's
folder. The pane of the case is its agterm session, so that the close of its own pane answers and
another pane's close does not."""

import json
import sys
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem import __main__ as entry
from lem.board import look
from lem.cli import lazy
from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "fix-the-login"
PANE = "S-PANE"


def manifests(tmp_path: Path, plugin: str, app: str) -> tuple[Path, Path]:
    """The plugin's folder and the app's, each with a manifest of the version given."""
    folders = (tmp_path / "plugin", tmp_path / "app")
    for folder, number in zip(folders, (plugin, app), strict=True):
        (folder / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (folder / ".claude-plugin" / "plugin.json").write_text(
            json.dumps({"name": "lem", "version": number})
        )
    return folders


def test_a_mismatch_refuses_a_normal_command_and_the_hand_over_answers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plugin, app = manifests(tmp_path, "0.4.1", "0.4.2")
    monkeypatch.setattr(paths, "root", lambda: app)
    environ = {"LEM_PLUGIN_ROOT": str(plugin), "AGTERM_SESSION_ID": PANE}
    repo = str(tmp_path / "repo")
    refused = (
        ["land", "checks", SLUG],
        ["--repo", repo, "land", "checks", SLUG],
        ["task", "move", SLUG, "building"],
        ["session", "next", SLUG],
        ["session", "close", SLUG, "--session", "S-OTHER"],
    )
    for argv in refused:
        envelope = entry.refusal(argv, environ)
        code = envelope.refusal.code if envelope and envelope.refusal else None
        assert code == "version", argv
    answering = (
        ["session", "next", SLUG, "--update"],
        ["session", "close", SLUG, "--session", PANE],
        ["session", "handoff"],
        ["task", "show", SLUG],
        ["--repo", repo, "task", "show", SLUG],
        ["help"],
        ["--help"],
        ["-h"],
        ["version"],
        ["doctor"],
        ["uninstall"],
    )
    for argv in answering:
        assert entry.refusal(argv, environ) is None, argv
    manifests(tmp_path, "0.4.2", "0.4.2")
    assert entry.refusal(["land", "checks", SLUG], environ) is None


def exit_of() -> int | str | None:
    """Run `lem` in this process on `sys.argv`; the code it exited with."""
    with pytest.raises(SystemExit) as exited:
        entry.main()
    return exited.value.code


def test_the_command_stops_before_it_is_dispatched(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsysbinary: pytest.CaptureFixture[bytes],
) -> None:
    plugin, app = manifests(tmp_path, "0.4.1", "0.4.2")
    monkeypatch.setattr(paths, "root", lambda: app)
    monkeypatch.setenv("LEM_PLUGIN_ROOT", str(plugin))
    monkeypatch.delenv("LEM_TASK", raising=False)
    monkeypatch.setattr(sys, "argv", ["lem", "land", "checks", SLUG])
    monkeypatch.setattr(look, "looked", lambda first, environ: None)
    calls: list[list[str]] = []

    def dispatch(argv: list[str]) -> int:
        calls.append(argv)
        return 0

    monkeypatch.setattr(lazy, "main", dispatch)
    assert exit_of() == 1
    printed = msgspec.json.decode(capsysbinary.readouterr().out)
    assert (printed["ok"], printed["refusal"]["code"]) == (False, "version")
    assert calls == []
    manifests(tmp_path, "0.4.2", "0.4.2")
    assert exit_of() == 0
    assert calls == [["land", "checks", SLUG]]
