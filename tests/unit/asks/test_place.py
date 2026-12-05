"""The one place of each ask of a task (criteria 1, 2, 3, 7 and 8 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 1): in a talk the task's session alone, a
line or one page over it, with nothing sent and no Inbox that must run; past the owner's yes, or
in a task he does not talk with, the task's Inbox thread alone, with one line in the session; and
Lem's pick when the task goes alone. The place is read in the write that records the ask."""

import json
import os
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT, record
from lem.app.asks import (
    criteria_put,
    page_start,
    put,
    put_alone,
    recorded,
    send,
    stored,
)
from lem.app.asks import inbox as inboxes
from lem.app.asks.page_where import Where
from lem.app.decisions.writing import updated
from lem.cli import lazy
from lem.kernel import clock, paths
from lem.kernel.errors import Refusal
from lem.model.asks import kept, made, place
from lem.records.approvals import Approval
from lem.records.asks import Ask
from lem.records.busy import Busy
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.decisions import Taken
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.asks import world
from unit.criteria.world import FULL, SMALL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
NIGHT = date(2026, 12, 5)
COLUMN = "May the export keep the old column name for one release?"
# Criterion 3's question past the owner's yes: a bare yes or no.
COLUMN_ASK = f"""# The old column

:::question
{COLUMN}

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""
# Two questions under a title that names neither of them.
UNNAMED = world.TWO_ASK.replace("# The export form\n", "# Two more things\n")
APPROVED = Approval(
    number=1,
    at=MOMENT,
    by="owner",
    size="full",
    why="the export changes",
    digest="d",
    criteria=(Criterion(number=1, text="The export keeps the order."),),
)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A workspace whose task, gift-note's form, runs with the owner in its interview."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def busy() -> None:
    """His "busy" on the machine, said at eight."""
    said = Busy(word="busy", at=EIGHT, machine="macbook")
    busy_file.said(paths.home(os.environ), said)


def put_file(
    checkout: Path, fake: FakePlannotator, text: str
) -> put.Put | put_alone.Took:
    """`lem ask put SLUG --file FILE` of the session, with `text` in FILE."""
    asked = recorded.Asked(
        path=world.ask_file(checkout.parent / "session", text), claude=world.SESSION
    )
    return put.put(checkout, world.SLUG, asked, fake)


def test_in_a_talk_three_questions_are_one_page_over_the_session_and_the_inbox_gets_nothing(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", world.INTERVIEW_ASK)
    said = world.put_ask(checkout, fake, path)
    ask = world.ask_of(checkout)
    assert (ask.place, ask.kind, ask.receipt) == ("session", "page", None)
    assert said.say == f"A page over the session: lem ask page {world.SLUG} {ask.id}"
    assert said.thread == ""
    assert fake.messages == []
    assert kept.unsent(world.read(checkout)) == ()
    shown = world.show_asks(checkout, fake)
    assert shown.sent == ()
    assert fake.messages == []


def test_in_a_talk_a_bare_yes_or_no_is_one_line_with_its_question_alone(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    said = world.put_ask(checkout, fake, path)
    assert said.kind == "line"
    assert said.say == "Keep the empty cell for a missing note?"
    assert world.ask_of(checkout).place == "session"
    assert fake.messages == []


def test_a_talks_ask_is_put_while_the_inbox_is_down_and_nothing_refuses_it(
    checkout: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    stopped = FakePlannotator(inbox_runs=False)
    monkeypatch.setattr(inboxes, "bound", lambda folder, environ: stopped)
    path = world.ask_file(tmp_path / "session", world.INTERVIEW_ASK)
    argv = ["--repo", str(checkout), "ask", "put", world.SLUG, "--file", str(path)]
    code = lazy.main(argv)
    result = json.loads(capsys.readouterr().out)
    assert code == 0, result
    assert world.ask_of(checkout).place == "session"
    assert stopped.messages == []


def test_past_his_yes_a_question_goes_to_the_inbox_alone_with_one_line_and_no_page(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(
        checkout, status="building", hold=None, criteria=Criteria(approvals=(APPROVED,))
    )
    path = world.ask_file(tmp_path / "session", COLUMN_ASK)
    said = world.put_ask(checkout, fake, path)
    ask = world.ask_of(checkout)
    assert ask.place == "inbox"
    ((sent, message),) = fake.messages
    assert message.thread == world.SLUG
    assert said.say == (
        f"{COLUMN} Answer in the Inbox ({sent.url}), or type your answer here."
    )
    folder = world.folder_of(checkout)
    where = Where(state=checkout / places.STATE, slug=world.SLUG, folder=folder)
    with pytest.raises(Refusal) as refused:
        page_start.checked(where, ask.id, fake, again=False)
    assert refused.value.code == "ask-in-inbox"
    assert sent.url in refused.value.why
    assert f"lem ask took {world.SLUG} --typed" in refused.value.fix
    assert fake.pages == []


def test_an_inbox_ask_of_two_questions_names_each_by_its_number_and_prompt(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    path = world.ask_file(tmp_path / "session", UNNAMED)
    said = world.put_ask(checkout, fake, path)
    ((sent, _),) = fake.messages
    assert said.say == (
        "Q1. Which export form, A or B? Q2. Keep the empty cell? (y/n) Answer in the Inbox "
        f"({sent.url}), or type your answer here."
    )
    assert "Two more things" not in said.say


def test_a_nights_task_asks_in_the_inbox_and_after_his_with_me_in_its_session(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    night = world.workspace(tmp_path / "night")
    world.task(night, night=NIGHT, mode="alone")
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    world.put_ask(night, fake, path)
    assert world.ask_of(night).place == "inbox"
    assert len(fake.messages) == 1
    back = world.workspace(tmp_path / "back")
    world.task(back, night=NIGHT, mode="with-owner", mode_since=EIGHT)
    world.put_ask(back, fake, path)
    assert world.ask_of(back).place == "session"
    assert len(fake.messages) == 1


INTERVIEW = world.INTERVIEW
FACT = world.FACT


def task_of(**fields: object) -> Task:
    """A task of the day with `fields`."""
    return record(world.SLUG, **{"status": "shaping", **fields}).task


@pytest.mark.parametrize(
    ("fields", "said", "where"),
    [
        pytest.param({"hold": INTERVIEW}, None, "session", id="the-interview"),
        pytest.param(
            {"hold": replace(INTERVIEW, on="criteria")}, None, "session", id="criteria"
        ),
        pytest.param(
            {"hold": replace(INTERVIEW, on="request")}, None, "session", id="request"
        ),
        pytest.param(
            {"hold": replace(INTERVIEW, on="order")}, None, "session", id="order"
        ),
        pytest.param({"hold": FACT}, None, "inbox", id="a-fact"),
        pytest.param({"hold": None}, None, "inbox", id="no-hold"),
        pytest.param(
            {"hold": INTERVIEW, "mode": "alone", "mode_since": EIGHT},
            None,
            "alone",
            id="go-alone",
        ),
        pytest.param({"hold": INTERVIEW}, "busy", "alone", id="busy"),
        pytest.param(
            {"hold": INTERVIEW, "mode": "with-owner", "mode_since": MOMENT},
            "busy",
            "alone",
            id="busy-after-with-me",
        ),
        pytest.param({"hold": INTERVIEW}, "back", "session", id="back"),
        pytest.param(
            {"hold": INTERVIEW, "night": NIGHT, "mode": "alone"},
            None,
            "inbox",
            id="a-night",
        ),
        pytest.param(
            {"hold": INTERVIEW, "night": NIGHT, "mode_since": EIGHT},
            "busy",
            "session",
            id="a-night-after-with-me-said-after-busy",
        ),
    ],
)
def test_the_place_of_a_question_is_read_from_the_task_and_the_machines_word(
    fields: dict[str, object], said: str | None, where: str
) -> None:
    word = None
    if said is not None:
        word = msgspec.convert(
            {"word": said, "at": EIGHT.replace(hour=7), "machine": "macbook"}, Busy
        )
    assert place.placed(task_of(**fields), word) == where


@pytest.fixture
def busy_in_the_write(monkeypatch: pytest.MonkeyPatch) -> None:
    """The owner says "busy" while the session's ask is stored: after the command's first check
    of the task, before the write that records the ask."""
    store = stored.stored

    def said_busy(text: str, source: Path, folder: Path, ask: Ask) -> str:
        busy()
        return store(text, source, folder, ask)

    monkeypatch.setattr(stored, "stored", said_busy)


@pytest.mark.usefixtures("busy_in_the_write")
def test_a_busy_said_between_the_check_and_the_write_takes_the_ask_in_that_write(
    checkout: Path, fake: FakePlannotator
) -> None:
    done = put_file(checkout, fake, world.INTERVIEW_ASK)
    assert isinstance(done, put_alone.Took)
    ask = world.ask_of(checkout)
    assert ask.receipt is None
    assert [(one.state, one.went_alone) for one in ask.questions] == [
        ("withdrawn", True)
    ] * 3
    record = world.read(checkout)
    takens = [one for one in record.task.decisions if isinstance(one, Taken)]
    assert record.task.owner_review is not None
    assert [(one.chose, one.why) for one in takens if one.by == "lem"] == [
        (chose, f"the task goes alone: ask {ask.id}, question {number}")
        for number, chose in enumerate(("A", "Yes", "Date and Title"), start=1)
    ]
    assert [(one.number, one.chose) for one in done.picks] == [
        (1, "A"),
        (2, "Yes"),
        (3, "Date and Title"),
    ]
    assert done.guesses_due == ()
    assert "goes alone" in done.say
    assert fake.messages == []
    assert kept.unsent(world.read(checkout)) == ()


@pytest.mark.usefixtures("busy_in_the_write")
def test_a_busy_said_between_the_check_and_the_write_refuses_the_criterias_ask_there(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, FULL)
    with pytest.raises(Refusal) as refused:
        criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    assert refused.value.code == "goes-alone"
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        pytest.param(FULL, "page", id="the-standard-tracks-set"),
        pytest.param(SMALL, "line", id="the-fast-tracks-one-criterion"),
    ],
)
def test_in_a_talk_the_criteria_wait_in_the_session_with_no_message_and_no_copy(
    tmp_path: Path, text: str, kind: str
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, text)
    stopped = FakePlannotator(inbox_runs=False)
    said = criteria_put.put(checkout, world.SLUG, world.SESSION, stopped)
    ask = world.ask_of(checkout)
    assert (ask.place, ask.kind, ask.attachments, ask.receipt) == (
        "session",
        kind,
        (),
        None,
    )
    expected = (
        f"Approve the criteria of {world.SLUG}?"
        if kind == "line"
        else f"A page over the session: lem ask page {world.SLUG} {ask.id}"
    )
    assert said.say == expected
    assert stopped.messages == []


def test_under_busy_the_criteria_of_a_request_somebody_else_wrote_go_to_the_inbox(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    someone = Shape(type="feat", why="a ticket", track="full", someone_else=True)
    world.task(checkout, hold=world.CRITERIA, shape=someone)
    (world.folder_of(checkout) / "criteria.md").write_text(FULL, encoding="utf-8")
    busy()
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    ask = world.ask_of(checkout)
    assert ask.place == "inbox"
    assert ask.attachments == (f"ask/{ask.id}/criteria.md",)
    ((_, message),) = fake.messages
    assert len(message.attachments) == 1


def test_no_path_sends_an_ask_of_a_talk(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    world.put_ask(checkout, fake, path)
    ask = world.ask_of(checkout)
    state = checkout / places.STATE
    with pytest.raises(Refusal) as refused:
        send.sent(fake, (state, world.SLUG), ask, made.SERVER, clock.now())
    assert refused.value.code == "ask-in-session"
    assert fake.messages == []


# An ask as Lem 0.4.23 (`BEFORE`) wrote it: a page that ended `stopped`, an answer from the Inbox,
# its receipt, and a withdrawal still due.
OLD_ASK = {
    "id": "q1-20261205T080000Z",
    "kind": "page",
    "path": "ask/q1-20261205T080000Z/question.md",
    "digest": "abc",
    "title": "The export form",
    "thread": world.SLUG,
    "idempotency_key": f"lem-{world.SLUG}-q1-20261205T080000Z",
    "asked": "2026-12-05T08:00:00Z",
    "questions": [
        {
            "number": 1,
            "block": "question",
            "prompt": "Which export form, A or B?",
            "options": ["A", "B"],
            "recommended": "A",
            "key": "q-1",
            "state": "answered",
            "answer": {
                "words": "B",
                "picked": ["B"],
                "source": "inbox",
                "at": "2026-12-05T08:10:00Z",
                "reply": "msg_2",
            },
        }
    ],
    "receipt": {
        "message_id": "msg_1",
        "thread_id": "thr_1",
        "url": "http://localhost:19432/inbox/thr_1",
        "at": "2026-12-05T08:00:01Z",
        "sender": {"by": "session", "claude": world.SESSION},
    },
    "pages": [
        {
            "number": 1,
            "keys": ["1"],
            "pid": 4243,
            "address": "http://localhost:61201",
            "path": "ask/q1-20261205T080000Z/page-1/question.md",
            "opened": "2026-12-05T08:00:02Z",
            "ended": "stopped",
            "ended_at": "2026-12-05T08:10:00Z",
        }
    ],
    "due": [
        {
            "effect": "withdraw",
            "supersedes": ["msg_1/q-1"],
            "idempotency_key": f"lem-{world.SLUG}-q1-20261205T080000Z-answered-1",
            "body": "Answered.",
            "since": "2026-12-05T08:10:00Z",
        }
    ],
}


def keys_of(found: object) -> set[str]:
    """Every key of a decoded JSON value, with its path."""
    if isinstance(found, dict):
        return {
            f"{key}.{inner}" if inner else key
            for key, value in found.items()
            for inner in keys_of(value) | {""}
        }
    if isinstance(found, list):
        return set().union(*(keys_of(one) for one in found))
    return set()


def test_an_ask_of_the_release_before_reads_as_the_inboxes_and_keeps_each_old_key(
    checkout: Path,
) -> None:
    ask = msgspec.json.decode(msgspec.json.encode(OLD_ASK), type=Ask)
    assert ask.place == "inbox"
    state = checkout / places.STATE
    updated(state, world.SLUG, lambda found: kept.kept(found, ask))
    raw = json.loads((world.folder_of(checkout) / tasks.RECORD).read_text())
    (written,) = raw["task"]["asks"]
    assert keys_of(OLD_ASK) <= keys_of(written)
    assert "place" not in written
    again = world.ask_of(checkout)
    assert (again.place, again.receipt, again.due) == ("inbox", ask.receipt, ask.due)
    assert again.questions[0].answer is not None
    assert again.questions[0].answer.source == "inbox"


def test_a_hold_of_the_release_before_reads_as_the_inboxes() -> None:
    old = {
        "kind": "owner",
        "on": "order",
        "line": "the order waits",
        "since": "2026-12-05T08:00:00Z",
    }
    hold = msgspec.json.decode(msgspec.json.encode(old), type=OwnerHold)
    assert hold.place == "inbox"
    assert json.loads(msgspec.json.encode(hold)) == old
