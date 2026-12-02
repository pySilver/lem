"""The pick by time on the card's own waiter, with a clock and a read of agterm's input of the
test's: a card of a task past the owner's yes waits, its row says the rule, the waiter takes the
recommended option once the card waited the minutes since its first sight of the rule and the
owner was quiet as long, through the answer's transaction; its wait ends from Lem with the line
and the event's document that Lem wrote, the overlay closes, and the Inbox withdraws the
question with the line of what Lem took. An act of his in the same poll wins, unknown activity
takes nothing, and nothing else takes a card. No server, no agterm, no Inbox runs."""

import json
import os
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from lem.addons.inbox import taken
from lem.addons.inbox.records import Entry, Wait
from lem.app.asking import saved
from lem.app.asking.watch import Watch
from lem.app.owner import looking
from lem.board.duties import context, runner
from lem.cli import lazy
from lem.cli.ask import context as ask_context
from lem.cli.ask import waiting
from lem.hooks import heard
from lem.model.decisions import event
from lem.model.owner import picked
from lem.model.owner import waiting as owner_waiting
from lem.records.decisions import Taken
from lem.store import places, tasks
from unit.ask.conftest import PAGE, SLUG
from unit.ask.test_picture import WHOLE, past_yes

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.decisions import Decision
    from unit.ask.conftest import Agterm
    from unit.board.service.given import Board

RULE = "[auto_pick]\non = true\nminutes = 30\n"
LONG = timedelta(hours=2)


@dataclass
class Clock:
    """The waiter's clock and agterm's input, as the test moves them."""

    at: datetime
    idle: timedelta | None = LONG

    def now(self) -> datetime:
        return self.at

    def input(self, _environ: object) -> timedelta | None:
        return self.idle


def opened(board: Board, tmp_path: Path, spec: dict[str, object] = WHOLE) -> Clock:
    """The owner's rule on, a card of the task past his yes put up with `--no-wait`, his last
    message an hour before it; the clock at the card's asking."""
    past_yes(board)
    board.home.mkdir(parents=True, exist_ok=True)
    (board.home / "settings.toml").write_text(RULE)
    path = tmp_path / "card.json"
    path.write_text(json.dumps(spec), encoding="utf-8")
    assert lazy.main(["ask", "ask", str(path), "--no-wait"]) == 0
    asked = saved.question(board.state / "tasks" / SLUG, PAGE)
    assert asked is not None
    stamp = board.home / heard.NAME
    stamp.write_bytes(b"")
    old = (asked.asked - timedelta(hours=1)).timestamp()
    os.utime(stamp, (old, old))
    return Clock(at=asked.asked)


def watch_of(board: Board, clock: Clock) -> Watch:
    """The waiter's watch, with the test's clock and agterm."""
    environ = dict(os.environ)
    return Watch(home=board.home, environ=environ, now=clock.now, idle=clock.input)


def polled(watch: Watch, clock: Clock, after: timedelta) -> dict[str, object] | None:
    """One poll of the waiter, `after` past the clock's moment now."""
    clock.at += after
    here = ask_context.here()
    assert here is not None
    return waiting.poll(here, PAGE, watch)


def decisions(board: Board) -> tuple[Decision, ...]:
    """The decisions of the task on record."""
    return tasks.read(board.state, SLUG).task.decisions


def test_the_waiter_takes_the_card_after_the_minutes_and_its_wait_ends_from_lem(
    board: Board,
    terminal: Agterm,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    clock = opened(board, tmp_path)
    capsys.readouterr()
    here = context.bound(places.workspace(board.checkout), os.environ, board.home)
    seen = looking.looked(here, clock.at)
    rows = owner_waiting.rows(seen.looks, away=False, now=clock.at)
    (row,) = [one for one in rows if one.kind == "card"]
    assert row.takes == (
        "With no answer, Lem takes the recommended option after 30 minutes with no "
        "message and no input from the owner."
    )
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    assert polled(watch, clock, timedelta(minutes=29)) is None
    assert decisions(board) == ()
    result = polled(watch, clock, timedelta(minutes=2))
    assert result is not None
    (decision,) = decisions(board)
    assert isinstance(decision, Taken)
    assert (decision.by, decision.chose, decision.waited) == ("lem", "A dash", 31)
    assert (result["outcome"], result["from"], result["event"]) == (
        "answered",
        "lem",
        "event-1.md",
    )
    assert result["said"] == picked.said(decision)
    assert terminal.shown is None
    document = (board.state / "tasks" / SLUG / "event-1.md").read_text()
    assert "## What Lem took" in document
    assert event.BUILT in document
    wait = Wait(key=f"card:{SLUG}:card:{PAGE}", task=SLUG, kind="card", since=clock.at)
    assert taken.line(board.state, Entry(wait=wait, key="k")) == picked.said(decision)


def test_the_rule_switched_on_over_an_old_card_takes_it_only_after_its_minutes(
    board: Board, tmp_path: Path
) -> None:
    clock = opened(board, tmp_path)
    clock.at += timedelta(hours=3)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    assert polled(watch, clock, timedelta(minutes=29)) is None
    assert decisions(board) == ()
    assert polled(watch, clock, timedelta(minutes=2)) is not None
    assert len(decisions(board)) == 1


@pytest.mark.parametrize(
    "unknown", ["no-stamp", "agterm-does-not-answer", "input-5-minutes-ago"]
)
def test_unknown_or_recent_activity_takes_nothing(
    board: Board, tmp_path: Path, unknown: str
) -> None:
    clock = opened(board, tmp_path)
    if unknown == "no-stamp":
        (board.home / heard.NAME).unlink()
    idle = {"agterm-does-not-answer": None, "input-5-minutes-ago": timedelta(minutes=5)}
    clock.idle = idle.get(unknown, LONG)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    assert polled(watch, clock, timedelta(minutes=31)) is None
    assert decisions(board) == ()


@pytest.mark.parametrize(
    "payload",
    [
        {"status": "answered", "answers": {"answer": {"labels": ["A zero"]}}},
        {"status": "chat"},
    ],
    ids=["his-answer", "discuss-in-chat"],
)
def test_his_act_in_the_same_poll_as_a_due_pick_wins(
    board: Board, terminal: Agterm, tmp_path: Path, payload: dict[str, object]
) -> None:
    clock = opened(board, tmp_path)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    terminal.outcome = "submitted"
    terminal.payload = json.dumps(payload)
    result = polled(watch, clock, timedelta(minutes=31))
    assert result is not None
    assert result["from"] == "session"
    assert decisions(board) == ()
    (asked,) = tasks.read(board.state, SLUG).task.questions
    assert asked.answer is not None
    assert asked.answer.decision is None


def test_a_card_marked_never_is_not_taken_and_nothing_else_takes_a_card(
    board: Board, tmp_path: Path
) -> None:
    marked = {
        **WHOLE,
        "undo": "",
        "irreversible": "the next step drops last year's sales",
    }
    clock = opened(board, tmp_path, marked)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    assert polled(watch, clock, timedelta(hours=3)) is None
    assert decisions(board) == ()
    # no duty of the board's server takes a card, and `lem ask close` polls with no watch
    assert not [one for one in runner.DUTIES if one.endswith(".pick")]
    here = ask_context.here()
    assert here is not None
    assert waiting.poll(here, PAGE) is None
