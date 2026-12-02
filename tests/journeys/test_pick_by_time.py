"""A pick by time end to end, on the world of `test_skeleton.py`: a fast task past the owner's
yes puts a card up in its session, the card waits with no message of his, the board server's
duty takes its recommended option at a later moment of the test's clock, the task goes on, its
proposal is refused until the session wrote the event's document, and the pull request is then
not green, names the pick and holds the document, and its merge is the owner's.
"""

import os
from datetime import timedelta
from typing import TYPE_CHECKING

from fakes.terminal import FakeTerminal
from journeys.agent import CLEAN_READ, ok, refused, small_built
from journeys.test_skeleton import SLUG, SUBJECT, made
from lem.app import wiring
from lem.app.asking import form, saved
from lem.board.duties import context
from lem.board.duties import pick as pick_duty
from lem.board.duties.context import Duty
from lem.board.duties.memory import Kept
from lem.ports.place import Place
from lem.ports.terminal import Pane
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    type Capsys = pytest.CaptureFixture[str]

PAGE = "p-dash"
CARD: dict[str, object] = {
    "prompt": "What should an empty cell of the README table show?",
    "agreed": "criterion 1, the README spells receive.",
    "case": ["A row of the table has no value.", "Its cell is empty."],
    "options": [
        {
            "id": "dash",
            "label": "A dash",
            "subtitle": "the reader sees that no value was given",
            "recommended": "a reader tells it from a zero",
        },
        {"id": "blank", "label": "A blank", "subtitle": "the reader sees nothing"},
    ],
    "holds": ["the table of the README"],
    "stakes": "what a reader of the README sees",
}
DOCUMENT = """# Lem took “A dash” for an empty cell of the README table

## What was asked

**Agreed:** criterion 1, the README spells receive.

1. A row of the table has no value.
2. Its cell is empty.

## What Lem took

A dash, after the card waited 31 minutes with no answer of the owner.

## What was built on it

An empty cell of the README table shows a dash.

## The other options

- **A blank**: one line of the README changes, a minute of work.

## The ruling

- **Approve**: merge the pull request.
- **Changes**: say what to change in the task's session.
- **Start again another way**: `/lem drop SLUG`, then `/lem` with the other option.
- **Drop**: `/lem drop SLUG`.
"""


def test_a_card_with_no_answer_is_taken_by_time_and_the_pull_request_is_the_owners(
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
    ok(capsys, world, "task", "open", SLUG, "--ask", SUBJECT)
    session = ok(capsys, world, "session", "open", SLUG, "--why", "new")["result"]
    terminal.caller = session["session"]
    small_built(
        capsys,
        world,
        SLUG,
        {"README.md": "The README says receive.\n"},
        SUBJECT,
        opened=True,
    )

    # the session's agent runs and puts its card up; the owner's rule is on in his home file
    terminal.grounds[session["session"]] = ("/usr/local/bin/claude",)
    card = form.metadata(CARD, PAGE, session["session"])
    saved.keep(world.task_folder, card, b"<html></html>")
    home = tmp_path / "duty-home"
    home.mkdir()
    (home / "settings.toml").write_text("[auto_pick]\non = true\nminutes = 30\n")
    here = context.bound(places.workspace(world.checkout), os.environ, home)
    asked = saved.question(world.task_folder, PAGE)
    assert asked is not None
    later = asked.asked + timedelta(minutes=31)
    pick_duty.tick(Duty(name="repo", here=here, now=later, kept=Kept()))
    (decision,) = world.record()["task"]["decisions"]
    assert (decision["by"], decision["chose"], decision["waited"]) == (
        "lem",
        "A dash",
        31,
    )

    # the task goes on to its landing; propose needs the event's document
    while (
        step := ok(capsys, world, "land", "next", SLUG)["result"]["step"]
    ) != "propose":
        if step == "read":
            told = ok(capsys, world, "land", "read", SLUG)["result"]
            said = {**CLEAN_READ, "attempt": told["attempt"], "tip": told["tip"]}
            ok(
                capsys,
                world,
                "land",
                "read",
                SLUG,
                "--record",
                world.written("r.json", said),
            )
        else:
            ok(capsys, world, "land", step, SLUG)
    notes = ("--title", SUBJECT, "--notes", world.written("none.md", "none\n"))
    refusal = refused(capsys, world, "land", "propose", SLUG, *notes)
    assert refusal["code"] == "event-document"
    (world.task_folder / "event-1.md").write_text(DOCUMENT)
    ok(capsys, world, "land", "propose", SLUG, *notes)

    proposed = world.record()["landing"]["proposed"]
    assert (proposed["green"], proposed["who_acts"]) == (False, "owner")
    assert any(
        "by Lem after its card waited 31 minutes" in one for one in proposed["reasons"]
    )
    body = (world.task_folder / proposed["text"]).read_text()
    assert "<summary>The event of decision 1, event-1.md</summary>" in body
    assert "## The ruling" in body
