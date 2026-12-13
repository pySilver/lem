"""The hold of a task whose session cannot go on without a word that only a newer app has (the
plan live-sessions-take-a-new-release-without-a-stop, task 1; criterion 9): `lem task wait-app
SLUG`, run in a session whose plugin is newer than the app, puts the existing hold of a release
(`model/landing/waits_for.of_release`) with the app's release, the plugin's and the app's update
command; a read of the record on a newer release lifts it (`store/release_wait.lifted`), so the
owner's `brew upgrade` alone lets the task go on in the same session. It refuses when the app is
not behind the plugin, clears the owner's hold on a plan's read first (the build command after
his "build" is the one that needs the newer word), and refuses over any other hold.

Each case runs the verb in this process through `lem`'s command tree (`lem.cli.lazy.main`), with
the app that runs the tests (`paths.root`) and a plugin folder in `tmp_path`, and reads the
record the verb left."""

import json
import os
from typing import TYPE_CHECKING, Any

import msgspec
import pytest

from fakes.records import MOMENT
from lem.cli import lazy
from lem.hooks import versions
from lem.kernel import folders, paths
from lem.model.landing import waits_for
from lem.model.task import plan_read
from lem.records.holds import Blocked, OwnerHold
from lem.store import release_wait
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.holds import Hold
    from lem.store.places import Workspace

SLUG = "fix-the-login"
VERB = "wait-app"
# The release of the app that runs the tests, and a plugin's release older and newer than it.
APP = versions.version_of(str(paths.root()))
OLDER = "0.0.1"
NEWER = "999.0.0"
# The id of a Claude Code session whose try of a reload Lem's home holds.
TRIED = "a1b2c3"
PLAN_READ = OwnerHold(on=plan_read.PLAN, line=plan_read.LINE, since=MOMENT)


def plugin_of(tmp_path: Path, version: str) -> Path:
    """A plugin folder whose manifest names `version`."""
    folder = tmp_path / "plugin"
    (folder / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (folder / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "lem", "version": version})
    )
    return folder


def waited(
    space: Workspace,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    plugin: Path | None,
) -> tuple[int, dict[str, Any]]:
    """`lem --repo CHECKOUT task wait-app SLUG` in this process, in the task's session of the
    plugin `plugin`, or of none: its exit code and the envelope it printed, or its standard
    error when it printed none."""
    monkeypatch.setenv("LEM_TASK", SLUG)
    monkeypatch.delenv("LEM_AGENT", raising=False)
    if plugin is None:
        monkeypatch.delenv("LEM_PLUGIN_ROOT", raising=False)
    else:
        monkeypatch.setenv("LEM_PLUGIN_ROOT", str(plugin))
    code = lazy.main(["--repo", str(space.checkout), "task", VERB, SLUG])
    out, err = capsys.readouterr()
    printed = msgspec.json.decode(out) if out.strip() else {"err": err}
    assert isinstance(printed, dict), out
    return code, printed


def released(found: Hold | None) -> Blocked:
    """The hold of a release for the app's release, with the plugin's release and the app's
    update command."""
    assert isinstance(found, Blocked), found
    assert release_wait.waited(found) == APP, found
    assert NEWER in found.why, found
    assert versions.APP_UPDATE in found.fix, found
    return found


@pytest.mark.parametrize(
    ("status", "hold"),
    [
        pytest.param("building", None, id="no-hold"),
        pytest.param("planned", PLAN_READ, id="plan-read"),
    ],
)
def test_criterion_9_the_wait_puts_the_release_hold_that_a_newer_release_lifts(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    status: str,
    hold: Hold | None,
) -> None:
    """The app is behind the session's plugin: the verb puts the hold of a release, in place of
    the owner's hold on a plan's read, and keeps the task's status; a read on the plugin's
    release lifts it."""
    space = workspace(tmp_path / "repo")
    made(space, SLUG, status=status, hold=hold)
    code, printed = waited(space, monkeypatch, capsys, plugin_of(tmp_path, NEWER))
    assert (code, printed.get("ok")) == (0, True), printed
    found = read(space, SLUG)
    assert found.task.status == status
    released(found.task.hold)
    assert waits_for.release_of(found.task) == APP
    assert release_wait.lifted(found, NEWER).task.hold is None


@pytest.mark.parametrize(
    ("plugin_version", "hold"),
    [
        pytest.param(OLDER, None, id="older-plugin"),
        pytest.param(APP, None, id="same-release"),
        pytest.param(None, None, id="no-plugin"),
        pytest.param(
            NEWER,
            OwnerHold(on="criteria", line="the owner reads the criteria", since=MOMENT),
            id="criteria-hold",
        ),
        pytest.param(
            NEWER,
            Blocked(
                why=f"{waits_for.STEP} the checks need git",
                fix="his go on",
                since=MOMENT,
            ),
            id="step-hold",
        ),
    ],
)
def test_criterion_9_the_wait_refuses_when_the_app_is_not_behind_or_another_hold_stands(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    plugin_version: str | None,
    hold: Hold | None,
) -> None:
    """No hold stands on a session that can go on, and a hold that stands, but the plan read's,
    stays as it is."""
    space = workspace(tmp_path / "repo")
    made(space, SLUG, status="building", hold=hold)
    plugin = None if plugin_version is None else plugin_of(tmp_path, plugin_version)
    code, printed = waited(space, monkeypatch, capsys, plugin)
    assert (code, printed.get("ok")) == (1, False), printed
    assert isinstance(printed.get("refusal"), dict), printed
    assert read(space, SLUG).task.hold == hold


@pytest.mark.parametrize("status", ["checked_in", "did_not_take", "loaded"])
def test_criterion_9_after_a_reload_the_wait_reads_the_plugin_the_reload_loaded(
    tmp_path: Path,
    status: str,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Session A started on a plugin of the app's own release, whose folder `LEM_PLUGIN_ROOT`
    still names after a reload, and the reload loaded a newer one, whose folder the module
    that checked in wrote into the session's try in Lem's home: the app is behind the plugin
    the session runs now, so the verb puts the hold of a release (review 1, must-fix 1). A
    module that loaded after a reload the person typed writes it there too, over a record that
    did not take or into one of the status `loaded` (the plan
    hooks-hold-after-the-keg-of-the-old-release-is-gone, criterion 5)."""
    space = workspace(tmp_path / "repo")
    made(space, SLUG, status="building")
    reloaded = plugin_of(tmp_path / "reloaded", NEWER)
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", TRIED)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    tries = folders.home_marked(paths.home(os.environ)) / "reloads"
    tries.mkdir()
    record = {"session": TRIED, "status": status, "root": str(reloaded)}
    (tries / f"{TRIED}.json").write_text(json.dumps(record))
    started = plugin_of(tmp_path / "started", APP)
    code, printed = waited(space, monkeypatch, capsys, started)
    assert (code, printed.get("ok")) == (0, True), printed
    released(read(space, SLUG).task.hold)
