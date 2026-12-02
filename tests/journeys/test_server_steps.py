"""The board server takes the fixed steps of a landing (`board/duties/landing.py`): a task on the
fast track and one on the standard track go from `ready` to their review's due step with no
command of a session for `start`, `base` or `checks`, on real git and `LocalForge`; a restart of
the server while a run of the checks goes on starts no second run, and neither does one after the
run ended while no server ran; a session's own `lem land checks` and the server's run of it
refuse each other, in both orders; a conflict with the base is the session's, and the server
looks at it once.

The server's process runs in this process to its end (`tests/journeys/conftest.py`), but where a
case needs a run that goes on, which runs in a child of its own.
"""

import json
import os
import subprocess
import sys
from typing import TYPE_CHECKING, Any

import pytest

from journeys.landing.test_base import conflict_on_main
from journeys.landing.test_checks import (
    REACH,
    RUNNER,
    TESTS,
    Children,
    reached,
    settings,
)
from journeys.test_skeleton import SLUG, lem, made, upto
from journeys.test_standard_track import built, commit, planned, shaped
from lem.board.duties import context
from lem.board.duties import landing as duty_landing
from lem.board.duties.memory import Kept
from lem.kernel import clock
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from journeys.test_skeleton import World

type Capsys = pytest.CaptureFixture[str]
type Envelope = dict[str, Any]
# The commands the server takes, which no session runs in these journeys.
FIXED = ("start", "base", "checks")
TAKE = RUNNER.replace('"land", "checks"', '"serve", "take"')


def ticked(world: World, kept: Kept) -> None:
    """One tick of the server's duty of the fixed landing steps, on the journey's ports."""
    here = context.bound(
        places.workspace(world.checkout), os.environ, world.folder / "home"
    )
    duty_landing.tick(context.Duty(name="repo", here=here, now=clock.now(), kept=kept))


def next_of(capsys: Capsys, world: World) -> Envelope:
    """What `lem land next SLUG` prints."""
    return lem(capsys, world.checkout, "land", "next", SLUG)


def due(capsys: Capsys, world: World) -> tuple[str, str | None]:
    """The due step and who takes it."""
    result = next_of(capsys, world)["result"]
    return result["step"], result.get("actor")


def served_until(
    capsys: Capsys, world: World, kept: Kept, stop: str, ticks: int = 6
) -> list[str]:
    """Tick the server until `stop` is due: each due step before it, which the rule gave the
    server."""
    seen: list[str] = []
    for _ in range(ticks):
        step, actor = due(capsys, world)
        if step == stop:
            return seen
        assert (step, actor) in {(one, "server") for one in FIXED}, (step, actor, seen)
        seen.append(step)
        ticked(world, kept)
    raise AssertionError(f"{stop} was not due after {ticks} ticks: {seen}")


def check_ends(world: World) -> list[str]:
    """The end of each run of the checks in the task's journal."""
    return [
        one["outcome"]
        for one in world.record()["journal"]
        if one["kind"] == "check-end"
    ]


def test_a_fast_task_goes_from_ready_to_its_review_with_no_session_command(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: Capsys,
    server_takes: list[str],
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    kept = Kept()
    assert served_until(capsys, world, kept, "read") == ["start", "base", "checks"]
    assert due(capsys, world) == ("read", "session")
    landing = world.record()["landing"]
    assert landing["started"]["round"] == 1
    assert landing["based"]["tip"] == landing["checked"]["tip"]
    assert landing["checked"]["outcome"] == "passed"
    assert check_ends(world) == ["passed"]
    for _ in range(3):
        ticked(world, kept)
    assert server_takes == [SLUG] * 4
    assert check_ends(world) == ["passed"]


def test_a_standard_task_goes_from_ready_to_its_review_with_no_session_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    shaped(capsys, world)
    built(capsys, world, planned(capsys, world))
    kept = Kept()
    assert served_until(capsys, world, kept, "polish") == ["start", "base"]
    assert due(capsys, world) == ("polish", "session")
    ticked(world, kept)
    assert due(capsys, world) == ("polish", "session")
    assert lem(capsys, world.checkout, "land", "polish", SLUG)["ok"] is True
    commit(world, {"NOTES.md": "a note the polish pass wrote\n"}, "docs: a note")
    assert lem(capsys, world.checkout, "land", "polish", SLUG, "--done")["ok"] is True
    assert served_until(capsys, world, kept, "read") == ["checks"]
    assert world.record()["landing"]["checked"]["outcome"] == "passed"


def test_a_conflict_with_the_base_is_the_sessions_and_the_server_looks_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: Capsys,
    server_takes: list[str],
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    conflict_on_main(world)
    kept = Kept()
    ticked(world, kept)
    found = next_of(capsys, world)["result"]
    assert (found["step"], found["actor"]) == ("base", "session")
    assert (
        "the session takes it: git's merge of the tip onto it has a conflict"
        in found["why"]
    )
    for _ in range(3):
        ticked(world, kept)
    assert server_takes == [SLUG, SLUG]
    refused = lem(capsys, world.checkout, "land", "base", SLUG)["refusal"]
    assert refused["code"] == "conflict"


@pytest.fixture
def children() -> Iterator[Children]:
    """The children a case starts, each ended when the case ends."""
    held = Children()
    yield held
    held.end_all()
    assert held.left() == []


def child_of(world: World, started: Children, *words: str) -> subprocess.Popen[str]:
    """`lem serve take SLUG`, or a session's `lem land checks SLUG`, in a child of its own,
    with the journey's ports."""
    runner = TAKE if words == ("serve", "take") else RUNNER
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-c",
        runner,
        str(TESTS),
        str(world.repo.checkout.parent),
        str(world.checkout),
        SLUG,
    ]
    proc = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    started.procs.append(proc)
    return proc


def held_checks(world: World, gate: Path) -> None:
    """Checks whose one command waits for the file `gate`, then passes."""
    line = f"while [ ! -f {gate} ]; do sleep 0.1; done"
    settings(world, f"[\"sh -c '{line}'\"]")


def running(capsys: Capsys, world: World) -> bool:
    """Whether a run of the task's checks holds its step lock now."""
    return bool(
        lem(capsys, world.checkout, "land", "checks", SLUG, "--status")["result"][
            "running"
        ]
    )


def test_a_restart_during_the_checks_and_after_their_end_starts_no_second_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: Capsys,
    server_takes: list[str],
    children: Children,
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gate = tmp_path / "go"
    held_checks(world, gate)
    assert served_until(capsys, world, Kept(), "checks") == ["start", "base"]
    proc = child_of(world, children, "serve", "take")
    reached(lambda: running(capsys, world), "its run of the checks")
    assert due(capsys, world) == ("checks", "server")
    assert json.loads((world.task_folder / "step.lock").read_text())["server"] is True
    for _ in range(3):
        ticked(world, Kept())
    assert server_takes == [SLUG, SLUG]
    second = lem(capsys, world.checkout, "serve", "take", SLUG)
    assert second["refusal"]["code"] == "step-held"
    gate.touch()
    proc.communicate(timeout=REACH)
    assert proc.returncode == 0
    assert check_ends(world) == ["passed"]
    ticked(world, Kept())
    assert server_takes == [SLUG, SLUG, SLUG]
    assert check_ends(world) == ["passed"]
    assert due(capsys, world) == ("read", "session")


def test_a_sessions_checks_and_the_servers_refuse_each_other_in_both_orders(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: Capsys,
    server_takes: list[str],
    children: Children,
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gate = tmp_path / "go"
    held_checks(world, gate)
    served_until(capsys, world, Kept(), "checks")
    session = child_of(world, children, "land", "checks")
    reached(lambda: running(capsys, world), "the session's run")
    assert "server" not in json.loads((world.task_folder / "step.lock").read_text())
    ticked(world, Kept())
    assert (
        lem(capsys, world.checkout, "serve", "take", SLUG)["refusal"]["code"]
        == "step-held"
    )
    gate.touch()
    session.communicate(timeout=REACH)
    assert check_ends(world) == ["passed"]

    held_checks(world, tmp_path / "again")
    assert due(capsys, world) == ("checks", "server")
    server = child_of(world, children, "serve", "take")
    reached(lambda: running(capsys, world), "the server's run")
    refused = lem(capsys, world.checkout, "land", "checks", SLUG)["refusal"]
    assert refused["code"] == "step-held"
    (tmp_path / "again").touch()
    server.communicate(timeout=REACH)
    assert check_ends(world) == ["passed", "passed"]
    assert (
        lem(capsys, world.checkout, "land", "checks", SLUG)["refusal"]["code"]
        == "not-due"
    )
