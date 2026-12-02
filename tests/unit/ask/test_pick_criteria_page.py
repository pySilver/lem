"""The criteria page's own waiter approves the criteria without the owner by his rule of a pick
by time, with a clock and a read of agterm's input of the test's: criteria that wait for his
yes after a read of the personas that passed, their page up in the task's session, the row's
line of the rule; the waiter approves them alone once the page waited the minutes and the owner
was quiet as long, closes the page in the same write, and its wait ends from Lem with the line.
The rule off, minutes not reached, his message or agterm input within them, a read that did
not pass or that read another text, and a night's task take nothing; his yes in the same poll
wins. No server, no agterm, no Inbox runs."""

import json
import os
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.asking import saved
from lem.app.asking.watch import Watch
from lem.app.criteria import marks
from lem.app.owner import looking
from lem.board.duties import context
from lem.cli import lazy
from lem.cli.ask import context as ask_context
from lem.cli.ask import turn
from lem.hooks import heard
from lem.model.owner import waiting
from lem.records.approvals import PersonaRead
from lem.records.criteria import Criteria
from lem.records.holds import OwnerHold
from lem.store import places, tasks
from unit.ask.conftest import PAGE, SESSION, SLUG

if TYPE_CHECKING:
    from datetime import date, datetime
    from pathlib import Path

    from lem.records.record import Record
    from unit.ask.conftest import Agterm
    from unit.board.service.given import Board

RULE = "[auto_pick]\non = true\nminutes = 30\n"
LONG = timedelta(hours=2)
CRITERIA = """## Acceptance criteria

Size: full, because the README and its check change together.

1. The README says receive, not recieve: `grep receive README.md` finds the line.
"""
SPEC = {
    "prompt": "Approve the criteria of keep-a-dash?",
    "options": [
        {"id": "yes", "label": "Approve"},
        {"id": "change", "label": "Change a criterion"},
    ],
}


@dataclass
class Clock:
    """The waiter's clock and agterm's input, as the test moves them."""

    at: datetime
    idle: timedelta | None = LONG

    def now(self) -> datetime:
        return self.at

    def input(self, _environ: object) -> timedelta | None:
        return self.idle


def waits(board: Board, night: date | None = None, **read: object) -> None:
    """The task's criteria in `criteria.md`, waiting for his yes after a read of them that
    passed, changed as `read` says; a night's task with `night`."""
    folder = board.state / "tasks" / SLUG
    sheet = folder / "criteria.md"
    sheet.write_text(CRITERIA, encoding="utf-8")
    found = tasks.read(board.state, SLUG)
    began = found.task.since
    done = PersonaRead(
        by="lem",
        started=began,
        ended=began + timedelta(seconds=1),
        asked=2,
        answered=2,
        families=("opus",),
        criteria=1,
        digest=marks.of_file(sheet),
    )
    hold = OwnerHold(on="criteria", line="the criteria wait for the owner", since=began)
    task = replace(
        found.task,
        hold=hold,
        night=night,
        criteria=Criteria(reads=(replace(done, **read),)),
    )
    tasks.update(board.state, SLUG, lambda one: replace(one, task=task), found.revision)


def opened(
    board: Board,
    tmp_path: Path,
    rule: str = RULE,
    night: date | None = None,
    **read: object,
) -> Clock:
    """The criteria that wait, the owner's rule written at the page's asking, their page put
    up with `--no-wait`, his last message an hour before it; the clock at the asking."""
    waits(board, night, **read)
    board.home.mkdir(parents=True, exist_ok=True)
    (board.home / "settings.toml").write_text(rule)
    path = tmp_path / "card.json"
    path.write_text(json.dumps(SPEC), encoding="utf-8")
    assert lazy.main(["ask", "ask", str(path), "--no-wait"]) == 0
    asked = saved.question(board.state / "tasks" / SLUG, PAGE)
    assert asked is not None
    stamp = board.home / heard.NAME
    stamp.write_bytes(b"")
    at = asked.asked.timestamp()
    old = (asked.asked - timedelta(hours=1)).timestamp()
    os.utime(stamp, (old, old))
    os.utime(board.home / "settings.toml", (at, at))
    return Clock(at=asked.asked)


def watch_of(board: Board, clock: Clock) -> Watch:
    """The waiter's watch in the task's session, with the test's clock and agterm."""
    return Watch(
        home=board.home,
        environ=dict(os.environ),
        session=SESSION,
        now=clock.now,
        idle=clock.input,
    )


def polled(watch: Watch, clock: Clock, after: timedelta) -> dict[str, object] | None:
    """One poll of the waiter, `after` past the clock's moment now."""
    clock.at += after
    here = ask_context.here()
    assert here is not None
    return turn.poll(here, PAGE, watch)


def record(board: Board) -> Record:
    return tasks.read(board.state, SLUG)


def test_the_waiter_approves_the_criteria_alone_after_the_minutes_and_ends_from_lem(
    board: Board,
    terminal: Agterm,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    clock = opened(board, tmp_path)
    capsys.readouterr()
    here = context.bound(places.workspace(board.checkout), os.environ, board.home)
    seen = looking.looked(here, clock.at)
    rows = waiting.rows(seen.looks, now=clock.at)
    assert [one.kind for one in rows] == ["criteria", "card"]
    row = rows[0]
    assert row.takes == (
        "With no answer, Lem approves the criteria without the owner after 30 minutes, "
        "with no message and no input from the owner: the pull request is then not "
        "green, and its merge is the owner's."
    )
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    assert polled(watch, clock, timedelta(minutes=29)) is None
    assert record(board).task.criteria.approvals == ()
    result = polled(watch, clock, timedelta(minutes=2))
    assert result is not None
    task = record(board).task
    (approval,) = task.criteria.approvals
    assert approval.by == "alone"
    assert task.hold is None
    page = next(one for one in task.questions if one.topic == "card")
    assert page.answer is not None
    assert (page.answer.option, page.answer.at) == ("closed", approval.at)
    assert (result["outcome"], result["from"]) == ("closed", "lem")
    assert result["said"] == (
        f"Lem approved the criteria without the owner at "
        f"{approval.at.strftime('%Y-%m-%d %H:%M UTC')} (approval 1): their page waited "
        "31 minutes with no answer of the owner. The pull request is not green for it, "
        "and its merge is the owner's."
    )
    assert terminal.shown is None


@pytest.mark.parametrize(
    "case",
    [
        "rule-off",
        "message-5-minutes-ago",
        "agterm-input-5-minutes-ago",
        "read-flagged",
        "read-split",
        "read-of-another-text",
        "a-nights-task",
    ],
)
def test_nothing_is_approved_when_the_rule_cannot_act(
    board: Board, tmp_path: Path, case: str
) -> None:
    from datetime import date

    rule = "" if case == "rule-off" else RULE
    reads: dict[str, dict[str, object]] = {
        "read-flagged": {"flagged": 1},
        "read-split": {"split": True},
        "read-of-another-text": {"digest": "another"},
    }
    read = reads.get(case, {})
    night = date(2026, 11, 25) if case == "a-nights-task" else None
    clock = opened(board, tmp_path, rule, night, **read)
    if case == "message-5-minutes-ago":
        at = (clock.at + timedelta(minutes=26)).timestamp()
        os.utime(board.home / heard.NAME, (at, at))
    if case == "agterm-input-5-minutes-ago":
        clock.idle = timedelta(minutes=5)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    assert polled(watch, clock, timedelta(minutes=31)) is None
    assert record(board).task.criteria.approvals == ()


def test_his_yes_on_the_page_in_the_same_poll_wins(
    board: Board, terminal: Agterm, tmp_path: Path
) -> None:
    clock = opened(board, tmp_path)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    yes = {"status": "answered", "answers": {"answer": {"labels": ["Approve"]}}}
    terminal.outcome, terminal.payload = "submitted", json.dumps(yes)
    result = polled(watch, clock, timedelta(minutes=31))
    assert result is not None
    assert (result["outcome"], result["from"]) == ("answered", "session")
    assert record(board).task.criteria.approvals == ()


def test_his_yes_in_his_inbox_before_the_write_refuses_it_and_the_page_closes(
    board: Board, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """His yes typed or replied came first: his approval ends the wait, the page is no
    longer the criteria's to approve, and the waiter takes nothing."""
    clock = opened(board, tmp_path)
    sheet = board.state / "tasks" / SLUG / "criteria.md"
    assert lazy.main(["criteria", "approve", SLUG, "--file", str(sheet)]) == 0
    capsys.readouterr()
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta(minutes=31)) is None
    (approval,) = record(board).task.criteria.approvals
    assert approval.by == "owner"
