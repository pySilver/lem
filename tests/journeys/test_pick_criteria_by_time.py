"""Criteria approved by time end to end, on the world of `test_standard_track.py`: a task on the
standard track ends its interview, the personas' read of its criteria passes, their page waits
in the task's session with no message and no input of the owner, the page's own waiter
approves them without him at a later moment of the test's clock and closes the page, the task
is built and lands, and the pull request is not green for the approval and its merge is the
owner's.
"""

from typing import TYPE_CHECKING

from fakes.terminal import FakeTerminal
from journeys.agent import ok
from journeys.test_pick_by_time import waiter
from journeys.test_skeleton import SLUG, made
from journeys.test_standard_track import (
    CRITERIA,
    built,
    onward,
    planned,
    prepared,
    step,
)
from lem.app import wiring
from lem.app.asking import by_time, form, saved
from lem.app.asking.watch import Claim
from lem.ports.place import Place
from lem.ports.terminal import Pane

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from journeys.test_skeleton import World

    type Capsys = pytest.CaptureFixture[str]

PAGE = "p-criteria"
PAGE_SPEC: dict[str, object] = {
    "prompt": "Approve the criteria of the README's word?",
    "options": [
        {"id": "yes", "label": "Approve"},
        {"id": "change", "label": "Change a criterion"},
    ],
}


def read(capsys: Capsys, world: World) -> None:
    """The interview's end, its criteria in the task's folder, and the personas' read of them,
    which nobody was confused by."""
    sheet = world.task_folder / "criteria.md"
    sheet.write_text(CRITERIA)
    ok(capsys, world, "task", "span", SLUG, "interview", "end")
    ok(capsys, world, "criteria", "read", SLUG, "start", "--by", "lem")
    digest = ok(capsys, world, "criteria", "digest", SLUG, "--file", str(sheet))
    done = ("--asked", "2", "--answered", "2", "--family", "opus", "--criteria", "1")
    ok(
        capsys,
        world,
        "criteria",
        "read",
        SLUG,
        "done",
        "--by",
        "lem",
        *done,
        "--flagged",
        "0",
        "--digest",
        digest["result"]["digest"],
    )


def test_criteria_with_no_answer_are_approved_by_time_and_the_pull_request_is_the_owners(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    terminal = wiring.bound(
        Place(checkout=world.checkout, home=tmp_path, environ={})
    ).terminal
    assert isinstance(terminal, FakeTerminal)
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude"))
    caller = Pane(id="S-MINE", name="main", workspace="W-1")
    terminal.panes[caller.id] = caller
    terminal.caller = caller.id
    ok(capsys, world, "task", "open", SLUG, "--ask", "the README says recieve; fix it")
    session = ok(capsys, world, "session", "open", SLUG, "--why", "new")["result"]
    terminal.caller = session["session"]
    shape = ("--type", "docs", "--why", "a word of the README and its check")
    then = ("--track", "full", "--then", "interview", "--wait", "interview")
    ok(capsys, world, "task", "read", SLUG, *shape, *then)
    ok(capsys, world, "task", "span", SLUG, "interview", "start")
    read(capsys, world)

    # the session puts the criteria page up; the owner's rule is on in his home file
    card = form.metadata(PAGE_SPEC, PAGE, session["session"])
    saved.keep(world.task_folder, card, b"<html></html>")
    asked = saved.question(world.task_folder, PAGE)
    assert asked is not None
    watch = waiter(tmp_path / "waiter-home", asked.asked, session["session"])
    # the page is shown in the session, and Lem's claim of it is the first act on it
    assert not by_time.took(watch, world.task_folder, PAGE, lambda: Claim(taken=True))
    assert by_time.took(watch, world.task_folder, PAGE, lambda: Claim(taken=True))
    task = world.record()["task"]
    (approval,) = task["criteria"]["approvals"]
    assert approval["by"] == "alone"
    assert task.get("hold") is None
    closed = saved.question(world.task_folder, PAGE)
    assert closed is not None
    assert closed.answer is not None
    assert closed.answer.option == "closed"

    # the task is built and lands; its pull request is not green and its merge is his
    built(capsys, world, planned(capsys, world))
    prepared(capsys, world)
    onward(capsys, world)
    step(capsys, world, "propose")
    proposed = world.record()["landing"]["proposed"]
    assert (proposed["green"], proposed["who_acts"]) == (False, "owner")
    assert any(
        one.startswith("the owner did not approve the criteria")
        for one in proposed["reasons"]
    )
