"""An update of Lem in the middle of a build: the task's session, which loaded the plugin of an
older release, meets the version guard at its next command; its hand-over waits while a step
holds the task and while the fresh session would load the old plugin, then opens a session of
the build, which takes the open span over and goes on to `ready`. The old pane is told to stop,
and can close only itself. The fresh session's plugin is the folder its launch loaded, through
the fake harness, so the journey fails when the launch would load the old plugin.

Each command runs through the tree in this process, as `tests/journeys/test_standard_track.py`
runs them, behind the version check that the command `lem` runs first (`lem.__main__.refusal`),
with the session's `LEM_PLUGIN_ROOT`, `LEM_TASK` and agterm pane.
"""

import json
import shlex
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec

from fakes.harness import FakeHarness
from fakes.terminal import FakeTerminal
from journeys.agent import ok
from journeys.test_skeleton import SLUG, lem, made, parses
from journeys.test_standard_track import (
    HANDOFF,
    commit,
    handed,
    interviewed,
    planned,
    started,
)
from lem.__main__ import refusal
from lem.app import wiring
from lem.ports.place import Place
from lem.ports.terminal import Pane
from lem.store import steps

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from journeys.test_skeleton import Envelope, World

    type Capsys = pytest.CaptureFixture[str]


def guarded(
    capsys: Capsys, world: World, environ: dict[str, str], *argv: str
) -> Envelope:
    """`lem ARGV` in the main checkout as the command `lem` runs it in a session of
    `environ`: the version check first, then the tree."""
    refused = refusal(["--repo", str(world.checkout), *argv], environ)
    if refused is not None:
        return {**json.loads(msgspec.json.encode(refused)), "code": 1}
    envelope = lem(capsys, world.checkout, *argv)
    if envelope["ok"]:
        parses(envelope)
    return envelope


def older_plugin(folder: Path) -> Path:
    """A plugin folder of a release before this app's."""
    (folder / ".claude-plugin").mkdir(parents=True)
    (folder / ".claude-plugin" / "plugin.json").write_text('{"version": "0.0.1"}')
    return folder


def in_build(capsys: Capsys, world: World, terminal: FakeTerminal) -> str:
    """The task through its shape into its build, with its builder's span open: the build
    session's id."""
    terminal.caller = "S-MINE"
    terminal.panes["S-MINE"] = Pane(id="S-MINE", name="main", workspace="W-1")
    ok(capsys, world, "task", "open", SLUG, "--ask", "the README says recieve; fix it")
    opened = ok(capsys, world, "session", "open", SLUG, "--why", "new")
    interviewed(capsys, world)
    started(capsys, world)
    shape = (opened["result"]["session"], "shape")
    build = handed(capsys, world, terminal, shape, "the criteria, approved")["result"]
    plan = planned(capsys, world, start=False)
    ok(capsys, world, "task", "build", plan)
    ok(capsys, world, "task", "span", SLUG, "task", "start", "--of", "1/1")
    return str(build["session"])


def test_a_build_that_meets_an_update_goes_on_in_a_fresh_session_of_the_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    ports = wiring.bound(Place(checkout=world.checkout, home=tmp_path, environ={}))
    terminal, harness = ports.terminal, ports.harness
    assert isinstance(terminal, FakeTerminal)
    assert isinstance(harness, FakeHarness)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude"))
    build = {"session": in_build(capsys, world, terminal)}

    terminal.caller = build["session"]
    older = older_plugin(tmp_path / "plugin-0.0.1")
    old = {
        "LEM_PLUGIN_ROOT": str(older),
        "LEM_TASK": SLUG,
        "AGTERM_SESSION_ID": build["session"],
    }
    stopped = guarded(
        capsys, world, old, "task", "move", SLUG, "ready", "--line", "built"
    )
    assert stopped["refusal"]["code"] == "version"
    fix = stopped["refusal"]["fix"]
    assert f"`task: {SLUG} · from build · written: YYYY-MM-DDTHH:MMZ`" in fix
    assert f"Run `lem session next {SLUG} --update`" in fix
    assert f"--session {build['session']} --why handoff --when-unselected" in fix
    with steps.step(world.task_folder.parents[1], SLUG, "sync", datetime.now(UTC)):
        waits = guarded(capsys, world, old, "session", "next", SLUG, "--update")
    assert (waits["ok"], waits["refusal"]["code"]) == (False, "at-work")

    commit(world, {"README.md": "The README says receive.\n"}, "docs: receive")
    written = datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ")
    (world.task_folder / "handoff.md").write_text(
        HANDOFF.format(
            slug=SLUG,
            phase="build",
            written=written,
            settled="task 1 of 1, committed",
            next="end the span task 1 of 1, whose builder ended, then move to ready",
        )
    )
    harness.installed = older
    behind = guarded(capsys, world, old, "session", "next", SLUG, "--update")
    assert behind["refusal"]["code"] == "update-unfinished"
    harness.installed = None
    over = guarded(capsys, world, old, "session", "next", SLUG, "--update")
    assert over["ok"] is True, over
    fresh = over["result"]
    assert (fresh["phase"], fresh["from"], fresh["old"]) == (
        "build",
        "build",
        build["session"],
    )
    brief = (world.task_folder / "session.md").read_text()
    assert "opened because: update" in brief
    assert f"read first: the record, `lem task show {SLUG}`, then the handoff" in brief
    gone = guarded(capsys, world, old, "land", "next", SLUG)["refusal"]["fix"]
    assert gone.startswith(f"this session handed {SLUG} over already")
    either = guarded(capsys, world, old, "session", "close", SLUG, "--why", "handoff")
    assert either["refusal"]["code"] == "version"
    close = shlex.split(over["next"]["command"])[1:]
    assert guarded(capsys, world, old, *close)["ok"] is True
    assert build["session"] in terminal.closed
    assert fresh["session"] not in terminal.closed

    terminal.caller = fresh["session"]
    loaded = harness.loaded[-1]
    assert loaded is not None
    new = {
        "LEM_PLUGIN_ROOT": str(loaded),
        "LEM_TASK": SLUG,
        "AGTERM_SESSION_ID": fresh["session"],
    }
    span = ("task", "span", SLUG, "task", "end", "--of", "1/1")
    assert guarded(capsys, world, new, *span)["ok"] is True
    moved = guarded(
        capsys, world, new, "task", "move", SLUG, "ready", "--line", "built"
    )
    assert moved["ok"] is True, moved
    assert world.record()["task"]["status"] == "ready"
