"""The path of a pick by time, on the board server's duty with a clock of the test's: a card of a
task past the owner's yes waits, its row says the rule, the time passes with no message of his,
the duty takes its recommended option, the card's own wait ends with it from Lem with the line
and the event's document to write, the overlay closes, and the Inbox withdraws the question with
the line of what Lem took. No server, no agterm, no Inbox runs."""

import json
import os
from datetime import timedelta
from typing import TYPE_CHECKING

from lem.addons.inbox import taken
from lem.addons.inbox.records import Entry, Wait
from lem.app.asking import saved
from lem.app.owner import looking
from lem.board.duties import context
from lem.board.duties import pick as pick_duty
from lem.board.duties.context import Duty
from lem.board.duties.memory import Kept
from lem.cli import lazy
from lem.hooks import heard
from lem.model.owner import picked, waiting
from lem.records.decisions import Taken
from lem.store import places, tasks
from unit.ask.conftest import PAGE, SLUG
from unit.ask.test_picture import WHOLE, past_yes

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    import pytest

    from lem.app.sessions.here import Here
    from unit.ask.conftest import Agterm
    from unit.board.service.given import Board

RULE = "[auto_pick]\non = true\nminutes = 30\n"


def here_of(board: Board) -> Here:
    """The workspace as the board server's duty binds it, with the board's home folder."""
    return context.bound(places.workspace(board.checkout), os.environ, board.home)


def ticked(board: Board, now: datetime) -> None:
    """One tick of the duty of the pick by time at `now`."""
    pick_duty.tick(Duty(name="shop", here=here_of(board), now=now, kept=Kept()))


def test_a_card_that_waited_with_no_message_of_his_is_taken_and_its_wait_ends(
    board: Board,
    terminal: Agterm,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    past_yes(board)
    board.home.mkdir(parents=True, exist_ok=True)
    (board.home / "settings.toml").write_text(RULE)
    spec = tmp_path / "whole.json"
    spec.write_text(json.dumps(WHOLE), encoding="utf-8")
    assert lazy.main(["ask", "ask", str(spec), "--no-wait"]) == 0
    capsys.readouterr()
    folder = board.state / "tasks" / SLUG
    asked = saved.question(folder, PAGE)
    assert asked is not None

    # the row says the rule before it happens
    seen = looking.looked(here_of(board), asked.asked)
    (row,) = [
        one
        for one in waiting.rows(seen.looks, away=False, now=asked.asked)
        if one.kind == "card"
    ]
    assert row.takes == (
        "With no answer, Lem takes the recommended option after 30 minutes with no "
        "message from the owner."
    )

    # 29 minutes, and a message of his 5 minutes before 31: nothing is taken
    ticked(board, asked.asked + timedelta(minutes=29))
    stamp = board.home / heard.NAME
    stamp.write_bytes(b"")
    five = (asked.asked + timedelta(minutes=26)).timestamp()
    os.utime(stamp, (five, five))
    ticked(board, asked.asked + timedelta(minutes=31))
    assert tasks.read(board.state, SLUG).task.decisions == ()

    # his last message 31 minutes before: the duty takes the recommended option
    old = asked.asked.timestamp()
    os.utime(stamp, (old, old))
    ticked(board, asked.asked + timedelta(minutes=31))
    task = tasks.read(board.state, SLUG).task
    (decision,) = task.decisions
    assert isinstance(decision, Taken)
    assert (decision.by, decision.chose, decision.waited) == ("lem", "A dash", 31)

    # the card's own wait ends with it, from Lem, and the overlay closes
    assert terminal.shown is not None
    assert lazy.main(["ask", "wait", PAGE, "--timeout", "1"]) == 0
    result = json.loads(capsys.readouterr().out)["result"]
    assert (result["outcome"], result["from"], result["event"]) == (
        "answered",
        "lem",
        "event-1.md",
    )
    assert result["said"] == picked.said(decision)
    assert result["answers"]["answer"]["labels"] == ["A dash"]
    assert terminal.shown is None

    # the Inbox withdraws its question with the line of what Lem took
    wait = Wait(
        key=f"card:{SLUG}:card:{PAGE}", task=SLUG, kind="card", since=asked.asked
    )
    assert taken.line(board.state, Entry(wait=wait, key="k")) == picked.said(decision)

    # a second tick takes nothing more
    ticked(board, asked.asked + timedelta(hours=2))
    assert len(tasks.read(board.state, SLUG).task.decisions) == 1


def test_a_card_marked_never_is_not_taken(
    board: Board, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    past_yes(board)
    board.home.mkdir(parents=True, exist_ok=True)
    (board.home / "settings.toml").write_text(RULE)
    spec = tmp_path / "never.json"
    marked = {**WHOLE, "irreversible": "the next step drops last year's sales"}
    spec.write_text(json.dumps(marked), encoding="utf-8")
    assert lazy.main(["ask", "ask", str(spec), "--no-wait"]) == 0
    capsys.readouterr()
    asked = saved.question(board.state / "tasks" / SLUG, PAGE)
    assert asked is not None
    assert asked.irreversible == "the next step drops last year's sales"
    ticked(board, asked.asked + timedelta(hours=3))
    assert tasks.read(board.state, SLUG).task.decisions == ()
