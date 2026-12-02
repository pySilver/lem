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
from subprocess import CompletedProcess
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.addons.inbox import taken
from lem.addons.inbox.records import Entry, Wait
from lem.app.asking import agterm_idle, by_time, saved
from lem.app.asking.watch import Watch
from lem.app.landing import pr_events
from lem.app.owner import looking
from lem.board.duties import context, runner
from lem.cli import lazy
from lem.cli.ask import context as ask_context
from lem.cli.ask import turn
from lem.hooks import agterm_process, heard
from lem.kernel.clock import now as clock_now
from lem.model.decisions import event
from lem.model.owner import picked
from lem.model.owner import waiting as owner_waiting
from lem.records.counted import Asked, Ended, Settled
from lem.records.decisions import Taken
from lem.store import places, tasks
from unit.ask.conftest import PAGE, SESSION, SLUG
from unit.ask.test_picture import WHOLE, past_yes
from unit.core.test_store_count import counted

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.decisions import Decision
    from lem.records.record import Record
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
    """The owner's rule on, written at the card's asking, a card of the task past his yes put
    up with `--no-wait`, his last message an hour before it; the clock at the card's
    asking."""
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
    written(board, asked.asked)
    return Clock(at=asked.asked)


def written(board: Board, moment: datetime) -> None:
    """The owner's settings file, last written at `moment`."""
    at = moment.timestamp()
    os.utime(board.home / "settings.toml", (at, at))


def watch_of(board: Board, clock: Clock, session: str = SESSION) -> Watch:
    """The waiter's watch in the agterm session `session`, with the test's clock and
    agterm."""
    environ = dict(os.environ)
    return Watch(
        home=board.home,
        environ=environ,
        session=session,
        now=clock.now,
        idle=clock.input,
    )


def polled(watch: Watch, clock: Clock, after: timedelta) -> dict[str, object] | None:
    """One poll of the waiter, `after` past the clock's moment now."""
    clock.at += after
    here = ask_context.here()
    assert here is not None
    return turn.poll(here, PAGE, watch)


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
    rows = owner_waiting.rows(seen.looks, now=clock.at)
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
    asked, ended, settled = [
        one
        for one in counted(board.state)
        if not isinstance(one, Ended | Asked) or one.on == "card"
    ]
    assert isinstance(asked, Asked)
    assert (asked.id, asked.task) == (f"card:{PAGE}", SLUG)
    assert ended == Ended(
        at=decision.at,
        task=SLUG,
        id=asked.id,
        on="card",
        how="taken",
        waited=31 * 60,
        words="A dash",
    )
    assert settled == Settled(
        at=decision.at, task=SLUG, by="lem", words=decision.what, chose="A dash"
    )
    assert terminal.shown is None
    document = (board.state / "tasks" / SLUG / "event-1.md").read_text()
    assert "## What Lem took" in document
    assert event.BUILT in document
    # a document that is not there is written again with Lem's facts at propose
    folder = board.state / "tasks" / SLUG
    (folder / "event-1.md").unlink()
    ((number, again),) = pr_events.texts(folder, tasks.read(board.state, SLUG))
    assert (number, again) == (1, document)
    wait = Wait(key=f"card:{SLUG}:card:{PAGE}", task=SLUG, kind="card", since=clock.at)
    assert taken.line(board.state, Entry(wait=wait, key="k")) == picked.said(decision)


@pytest.mark.parametrize(("changed", "taken"), [(40, True), (5, False)])
def test_the_minutes_count_from_the_settings_file_not_from_the_waiter(
    board: Board, tmp_path: Path, changed: int, *, taken: bool
) -> None:
    """A card asked 40 minutes ago, with the settings file last written `changed` minutes
    ago, and a waiter that started one second ago: the interval is the file's."""
    clock = opened(board, tmp_path)
    clock.at += timedelta(minutes=40)
    written(board, clock.at - timedelta(minutes=changed))
    watch = watch_of(board, clock)
    assert (polled(watch, clock, timedelta(seconds=1)) is not None) is taken
    assert len(decisions(board)) == int(taken)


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
@pytest.mark.parametrize("when", ["at-the-first-read", "just-before-the-claim"])
def test_his_act_in_the_same_poll_as_a_due_pick_wins(
    board: Board,
    terminal: Agterm,
    tmp_path: Path,
    payload: dict[str, object],
    when: str,
) -> None:
    """His act read first by the poll, or landing after that read and before Lem's claim of
    the page, ends the card as his, and no pick is written."""
    clock = opened(board, tmp_path)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    act = ("submitted", json.dumps(payload))
    if when == "at-the-first-read":
        terminal.outcome, terminal.payload = act
    else:
        terminal.first = act
        assert polled(watch, clock, timedelta(minutes=31)) is None
    result = polled(watch, clock, timedelta(seconds=1))
    assert result is not None
    assert result["from"] == "session"
    assert decisions(board) == ()
    (asked,) = tasks.read(board.state, SLUG).task.questions
    assert asked.answer is not None
    assert asked.answer.decision is None
    cards = [one for one in counted(board.state) if isinstance(one, Ended)]
    assert [(one.on, one.how, one.id) for one in cards] == [
        ("card", asked.answer.option, asked.id)
    ]


def test_his_dismiss_just_before_the_claim_ends_the_card_as_his(
    board: Board, terminal: Agterm, tmp_path: Path
) -> None:
    clock = opened(board, tmp_path)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    terminal.first = ("dismissed", None)
    assert polled(watch, clock, timedelta(minutes=31)) is None
    result = polled(watch, clock, timedelta(seconds=1))
    assert result is not None
    assert result["outcome"] == "dismissed"
    assert decisions(board) == ()


def test_only_the_waiter_of_the_cards_own_session_takes_it(
    board: Board, tmp_path: Path
) -> None:
    """A waiter that runs in another session, as an old one of a replaced session, takes
    nothing; the card's own one does."""
    clock = opened(board, tmp_path)
    old = watch_of(board, clock, session="S-OLD")
    assert polled(old, clock, timedelta()) is None
    assert polled(old, clock, timedelta(minutes=31)) is None
    assert decisions(board) == ()
    own = watch_of(board, clock)
    assert polled(own, clock, timedelta(seconds=1)) is not None
    assert len(decisions(board)) == 1


def test_a_card_marked_never_is_not_taken_and_nothing_else_takes_a_card(
    board: Board, tmp_path: Path, capsys: pytest.CaptureFixture[str]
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
    # no duty of the board's server takes a card
    assert not [one for one in runner.DUTIES if one.endswith(".pick")]


def test_lem_ask_close_of_a_due_card_never_enters_the_pick(
    board: Board,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The card is due on the real clock (asked and the settings written two hours ago, his
    last message older, no input for three hours), and the close through the command closes
    it: the pick is never entered, and no pick is written."""
    opened(board, tmp_path)
    capsys.readouterr()
    hours_ago = clock_now() - timedelta(hours=2)

    def older(record: Record) -> Record:
        (asked,) = record.task.questions
        task = replace(record.task, questions=(replace(asked, asked=hours_ago),))
        return replace(record, task=task)

    found = tasks.read(board.state, SLUG)
    tasks.update(board.state, SLUG, older, expect=found.revision)
    written(board, hours_ago)
    monkeypatch.setattr(agterm_idle, "idle", lambda _environ: timedelta(hours=3))
    clock = Clock(at=clock_now())
    assert watch_of(board, clock).due(board.state / "tasks" / SLUG, PAGE, clock.at)

    def entered(*_words: object) -> bool:
        raise AssertionError("lem ask close entered the pick")

    monkeypatch.setattr(by_time, "took", entered)
    assert lazy.main(["ask", "close", PAGE]) == 0
    assert json.loads(capsys.readouterr().out)["result"]["outcome"] == "closed"
    assert decisions(board) == ()


def test_a_claim_that_went_to_another_page_writes_no_pick_and_says_so(
    board: Board, terminal: Agterm, tmp_path: Path
) -> None:
    clock = opened(board, tmp_path)
    watch = watch_of(board, clock)
    assert polled(watch, clock, timedelta()) is None
    terminal.foreign = "P-OTHER"
    assert polled(watch, clock, timedelta(minutes=31)) is None
    assert decisions(board) == ()
    (said,) = watch.notices
    assert "answered the page P-OTHER" in said
    assert "must be asked again" in said
    assert "P-OTHER" in (board.home / "lem.log").read_text()
    assert turn.noticed({"outcome": "pending"}, watch)["notice"] == said


@pytest.mark.parametrize("path", ["a-new-wait", "lem-ask-close"])
def test_a_claim_with_no_pick_on_record_ends_the_card_as_closed_with_a_notice(
    board: Board,
    terminal: Agterm,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    path: str,
) -> None:
    """A waiter that stopped between its claim and its write left the page with Lem's value
    and no answer; the next wait or a close ends the card as closed, and says so."""
    opened(board, tmp_path)
    capsys.readouterr()
    terminal.shown = None
    terminal.outcome, terminal.payload = "submitted", by_time.CLAIM
    if path == "a-new-wait":
        here = ask_context.here()
        assert here is not None
        result = turn.poll(here, PAGE)
    else:
        assert lazy.main(["ask", "close", PAGE]) == 0
        result = json.loads(capsys.readouterr().out)["result"]
    assert result is not None
    assert result["outcome"] == "closed"
    assert result["notice"] == turn.UNFINISHED
    (asked,) = tasks.read(board.state, SLUG).task.questions
    assert asked.answer is not None
    assert (asked.answer.option, asked.answer.decision) == ("closed", None)


@pytest.mark.parametrize(
    ("windows", "trees", "idle"),
    [
        (
            [{"id": "W1", "open": True}],
            {"W1": {"idleMs": 120000}},
            timedelta(minutes=2),
        ),
        (
            [{"id": "W1", "open": True}, {"id": "W2", "open": True}],
            {"W1": {"idleMs": 900000}, "W2": {}},
            timedelta(minutes=15),
        ),
        ([], {}, None),
        ([{"id": "W1", "open": True}], {"W1": {}}, None),
        ([{"id": "W1", "open": False}], {"W1": {"idleMs": 1}}, None),
    ],
    ids=[
        "one-window",
        "a-window-with-no-input-is-left-out",
        "no-window",
        "no-window-reports-its-input",
        "no-open-window",
    ],
)
def test_agterms_sample_counts_only_with_a_window_that_reports_its_input(
    monkeypatch: pytest.MonkeyPatch,
    windows: list[dict[str, object]],
    trees: dict[str, dict[str, object]],
    idle: timedelta | None,
) -> None:
    def run(
        _environ: object, words: tuple[str, ...], **_flags: object
    ) -> CompletedProcess[str]:
        found = (
            {"windows": windows} if words[0] == "window" else {"tree": trees[words[-1]]}
        )
        return CompletedProcess(words, 0, json.dumps({"ok": True, "result": found}), "")

    monkeypatch.setattr(agterm_process, "run", run)
    assert agterm_idle.idle({}) == idle
