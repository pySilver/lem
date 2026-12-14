"""The command `lem` in a session whose plugin and app are two versions (the plan
live-sessions-take-a-new-release-without-a-stop, task 1; criteria 4 and 9): no command the app has
refuses for the versions, and a word the app lacks, in a session whose plugin is newer than the
app, ends with Click's usage error and one more line that names the app behind, its update
command and, in a task's session, the command that holds the task for the owner's update.

Each case runs the command in this process, through `lem`'s own entry (`lem.__main__.main`) or
its command tree (`lem.cli.lazy.main`), with the app that runs the tests (`paths.root`) and a
plugin folder in `tmp_path` whose manifest is older or newer than the app's. A line is checked by
the values it must carry, never by its words."""

import json
import os
import sys
from typing import TYPE_CHECKING

import pytest

from lem import __main__ as entry
from lem.board import look
from lem.cli import lazy
from lem.hooks import versions
from lem.kernel import folders, paths
from lem.records.journal.task import StateNoted
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "fix-the-login"
# The release of the app that runs the tests, and a plugin's release older and newer than it.
APP = versions.version_of(str(paths.root()))
OLDER = "0.0.1"
NEWER = "999.0.0"
# The state line a lead writes in `building`: criterion 4's `lem task note A ...`, read as
# "After", step 3, of the plan reads it.
LINE = "three builders run on tasks 1 to 3"
# A verb that no release of Lem has, as `lem NEW VERB` of criterion 9 is to an older app.
LACKED = "no-such-verb"
# The command that holds the task for the owner's update, which the line names in a task's
# session (task 1's new verb of `lem task`).
WAIT = f"lem task wait-app {SLUG}"
# The id of a Claude Code session whose try of a reload Lem's home holds.
TRIED = "a1b2c3"


def plugin_of(tmp_path: Path, version: str) -> Path:
    """A plugin folder whose manifest names `version`."""
    folder = tmp_path / "plugin"
    (folder / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (folder / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "lem", "version": version})
    )
    return folder


def session_of(
    monkeypatch: pytest.MonkeyPatch, plugin: Path, slug: str | None = SLUG
) -> None:
    """The environment of a Claude Code session that loaded the plugin `plugin`: a task's
    session of `slug`, or the owner's own session with no task for None."""
    monkeypatch.setenv("LEM_PLUGIN_ROOT", str(plugin))
    monkeypatch.delenv("LEM_AGENT", raising=False)
    for name in ("AGTERM_SESSION_ID", "AGT_SESSION_ID"):
        monkeypatch.delenv(name, raising=False)
    if slug is None:
        monkeypatch.delenv("LEM_TASK", raising=False)
    else:
        monkeypatch.setenv("LEM_TASK", slug)


def exit_of() -> int | str | None:
    """Run `lem` in this process on `sys.argv`; the code it exited with."""
    with pytest.raises(SystemExit) as exited:
        entry.main()
    return exited.value.code


@pytest.mark.parametrize(
    "plugin_version",
    [
        pytest.param(OLDER, id="older-plugin"),
        pytest.param(NEWER, id="newer-plugin"),
    ],
)
def test_a_command_the_app_has_answers_whatever_the_plugins_version(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    plugin_version: str,
) -> None:
    """Criterion 4 (an older plugin) and criterion 9's "everything else keeps working" (a newer
    one): task A's lead runs `lem task move A building --line ...`, the line is written, and the
    task stays in its phase."""
    space = workspace(tmp_path / "repo")
    made(space, SLUG, status="building")
    session_of(monkeypatch, plugin_of(tmp_path, plugin_version))
    monkeypatch.setattr(look, "looked", lambda words, environ: None)
    argv = ["--repo", str(space.checkout), "task", "move", SLUG, "building"]
    monkeypatch.setattr(sys, "argv", ["lem", *argv, "--line", LINE])
    code = exit_of()
    assert code == 0, capsys.readouterr()
    found = read(space, SLUG)
    assert found.task.status == "building"
    newest = found.journal[-1]
    assert isinstance(newest, StateNoted), found.journal
    assert newest.line == LINE


@pytest.mark.parametrize(
    ("slug", "named"),
    [
        pytest.param(SLUG, (versions.APP_UPDATE, WAIT), id="task"),
        pytest.param(None, (versions.APP_UPDATE,), id="no-task"),
    ],
)
def test_criterion_9_a_word_the_app_lacks_names_the_app_behind_and_its_update(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    slug: str | None,
    named: tuple[str, ...],
) -> None:
    """Session A runs on plugin 999.0.0 while the app is older, and its next step runs a verb
    that only the newer release has: Click's usage error, exit 2, and one more line on standard
    error with the app's release, the plugin's, `brew upgrade pySilver/tap/lem` and, in a
    task's session, the command that holds the task (plan, task 1). An older plugin, and one of
    the app's own release, get Click's error alone."""
    session_of(monkeypatch, plugin_of(tmp_path, NEWER), slug)
    code = lazy.main(["task", LACKED, SLUG])
    err = capsys.readouterr().err
    assert code == 2, err
    for value in (APP, NEWER, *named):
        assert value in err, (value, err)
    if slug is None:
        assert WAIT not in err, err
    for alone in (OLDER, APP):
        plugin_of(tmp_path, alone)
        code = lazy.main(["task", LACKED, SLUG])
        err = capsys.readouterr().err
        assert code == 2, err
        assert versions.APP_UPDATE not in err, (alone, err)
        assert WAIT not in err, (alone, err)


@pytest.mark.parametrize("status", ["checked_in", "did_not_take", "loaded"])
def test_criterion_9_after_a_reload_a_lacked_word_names_the_plugin_the_reload_loaded(
    tmp_path: Path,
    status: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Session A started on a plugin of the app's own release, and a reload loaded a newer
    one: `LEM_PLUGIN_ROOT` in its shell still names the folder of its start, and the module
    that checked in wrote its own folder into the session's try in Lem's home, by the id
    Claude Code gives the Bash tool. A word that only the newer release has gets the older
    app's line with the newer release (review 1, must-fix 1). A module that loaded after a
    reload the person typed writes it there too, over a record that did not take or into one
    of the status `loaded` (the plan hooks-hold-after-the-keg-of-the-old-release-is-gone,
    criterion 5)."""
    session_of(monkeypatch, plugin_of(tmp_path / "started", APP))
    reloaded = plugin_of(tmp_path / "reloaded", NEWER)
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", TRIED)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    tries = folders.home_marked(paths.home(os.environ)) / "reloads"
    tries.mkdir()
    record = {"session": TRIED, "status": status, "root": str(reloaded)}
    (tries / f"{TRIED}.json").write_text(json.dumps(record))
    code = lazy.main(["task", LACKED, SLUG])
    err = capsys.readouterr().err
    assert code == 2, err
    for value in (APP, NEWER, versions.APP_UPDATE, WAIT):
        assert value in err, (value, err)
