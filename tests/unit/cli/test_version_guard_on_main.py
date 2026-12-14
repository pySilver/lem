"""The versions on a Mac that runs `main` (the plan fresh-lem-after-each-merge, task 2): while
the app that runs is a build of `main`, no hook falls silent, whatever the version of the plugin
the session loaded, also at a release commit. That no `lem` command refuses for the versions, on
any app, is `test_each_command_answers_whatever_the_two_versions_until_the_plugin_folder_goes` in
`tests/hooks/test_host_versions.py`.

The app's own folder is the one a hook reads, `versions.app_root()`; the case points it at a build
folder of Lem's home folder, `main/builds/COMMIT/`, as the plan's "How it works" lays it out.
"""

import json
import sys
import types
from typing import TYPE_CHECKING

from lem.hooks import main as hook
from lem.hooks import versions
from lem.kernel import paths

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

COMMIT = "def5678"
# The module of a hook selector that only says that it answered, and with what `behind`.
PROBE = "lem_probe_selector"


def manifest(folder: Path, version: str) -> Path:
    """`folder` with Lem's manifest of `version`, as a plugin's or an app's files."""
    (folder / ".claude-plugin").mkdir(parents=True)
    (folder / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "lem", "version": version}), encoding="utf-8"
    )
    return folder


def checkout(folder: Path, version: str) -> Path:
    """A checkout of Lem's repository at `folder`, of release `version`."""
    manifest(folder, version)
    (folder / "skills" / "lem").mkdir(parents=True)
    (folder / "skills" / "lem" / "SKILL.md").write_text("# lem\n", encoding="utf-8")
    (folder / "src" / "lem").mkdir(parents=True)
    return folder


def build_of_main(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    """Lem's home folder whose switch says `main`, with the build of the release commit 0.4.30
    as `current`; the build's folder and the environment that names the home folder."""
    config = tmp_path / "config"
    home = config / "lem"
    folder = checkout(home / "main" / "builds" / COMMIT, "0.4.30")
    (folder / "built").write_text(f"{COMMIT}\n", encoding="utf-8")
    (home / "runs").write_text("main\n", encoding="utf-8")
    (home / "main" / "current").symlink_to(folder)
    return folder, {"XDG_CONFIG_HOME": str(config)}


def app_at(monkeypatch: pytest.MonkeyPatch, root: Path, package: Path) -> None:
    """Make the app that runs the one whose plugin files are `root`, in the package `package`."""
    monkeypatch.setattr(paths, "root", lambda _package=None: root)
    monkeypatch.setattr(paths, "PACKAGE", package)
    monkeypatch.setattr(versions, "app_root", lambda: str(root))


def test_no_hook_falls_silent_for_a_plugin_of_another_version_on_a_build_of_main(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tmp_path = tmp_path.resolve()
    folder, environ = build_of_main(tmp_path)
    plugin = manifest(tmp_path / "plugins" / "lem" / "0.4.29", "0.4.29")
    environ["CLAUDE_PLUGIN_ROOT"] = str(plugin)
    app_at(monkeypatch, folder, folder / "src" / "lem")
    probe = types.SimpleNamespace(answer=lambda _environ, behind: f"behind={behind}")
    monkeypatch.setitem(sys.modules, PROBE, probe)
    monkeypatch.setattr(hook, "SELECTORS", (("corrections", PROBE),))
    assert hook.run("corrections", environ) == "behind=None"
