"""An update of Lem in the middle of a build: the task's session, which loaded the plugin of an
older release, meets the version guard at its next command; it waits for its builder, writes its
handoff and hands the task over to a fresh session of the build, which goes on to `ready`.

Each command runs through the tree in this process, as `tests/journeys/test_standard_track.py`
runs them, behind the version check that the command `lem` runs first (`lem.__main__.refusal`),
with the session's `LEM_PLUGIN_ROOT` and `LEM_TASK`.
"""

import json
import shlex
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec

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
from lem.kernel import paths
from lem.ports.place import Place
from lem.ports.terminal import Pane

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


def test_a_build_that_meets_an_update_goes_on_in_a_fresh_session_of_the_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    terminal = wiring.bound(
        Place(checkout=world.checkout, home=tmp_path, environ={})
    ).terminal
    assert isinstance(terminal, FakeTerminal)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude"))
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

    terminal.caller = build["session"]
    old = {
        "LEM_PLUGIN_ROOT": str(older_plugin(tmp_path / "plugin-0.0.1")),
        "LEM_TASK": SLUG,
    }
    stopped = guarded(
        capsys, world, old, "task", "move", SLUG, "ready", "--line", "built"
    )
    assert stopped["refusal"]["code"] == "version"
    assert f"Run `lem session next {SLUG} --update`" in stopped["refusal"]["fix"]
    waits = guarded(capsys, world, old, "session", "next", SLUG, "--update")
    assert (waits["ok"], waits["refusal"]["code"]) == (False, "at-work")
    assert f"`lem task span {SLUG} task end --of 1/1`" in waits["refusal"]["fix"]

    commit(world, {"README.md": "The README says receive.\n"}, "docs: receive")
    ended = guarded(
        capsys, world, old, "task", "span", SLUG, "task", "end", "--of", "1/1"
    )
    assert ended["ok"] is True
    written = datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ")
    (world.task_folder / "handoff.md").write_text(
        HANDOFF.format(
            slug=SLUG,
            phase="build",
            written=written,
            settled="task 1 of 1, committed",
            next="move the task to ready",
        )
    )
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
    close = shlex.split(over["next"]["command"])[1:]
    assert guarded(capsys, world, old, *close)["ok"] is True
    assert build["session"] in terminal.closed

    terminal.caller = fresh["session"]
    new = {"LEM_PLUGIN_ROOT": str(paths.root()), "LEM_TASK": SLUG}
    moved = guarded(
        capsys, world, new, "task", "move", SLUG, "ready", "--line", "built"
    )
    assert moved["ok"] is True, moved
    assert world.record()["task"]["status"] == "ready"
