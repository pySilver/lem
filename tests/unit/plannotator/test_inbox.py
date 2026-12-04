"""The Inbox and the Board's cards of the Plannotator port, on a stand-in `plannotator`: each call
reads the status first, a message to a task's thread gives its ids, a card gives its id and
column, and a call when no Inbox runs is a refusal that names the Inbox and runs nothing that
could start one."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.ports.plannotator_cards import NewCard
from lem.ports.plannotator_inbox import Message
from unit.plannotator.stand_in import StandIn, status_of
from unit.plannotator.test_records import CAPABILITIES, CARD, CARDS, SENT, THREAD

if TYPE_CHECKING:
    from pathlib import Path

    from lem.adapters.plannotator import PlannotatorCli

STATUS = "inbox status"


@pytest.fixture
def stand_in(tmp_path: Path) -> StandIn:
    """A stand-in of its own for each case."""
    return StandIn(tmp_path)


def inbox(stand_in: StandIn, state: str, code: int, **plays: str) -> None:
    """The stand-in's Inbox in `state` (its status exits `code`), and each other command's
    output."""
    found: dict[str, dict[str, object]] = {
        STATUS: {"out": status_of(state), "code": code}
    }
    stand_in.play({**found, **{key: {"out": out} for key, out in plays.items()}})


def given_of(stand_in: StandIn, number: int) -> dict[str, object]:
    """The JSON the stand-in's call `number` read on its standard input."""
    call = stand_in.calls()[number]
    given = call["given"]
    assert isinstance(given, str)
    return json.loads(given)


@pytest.mark.parametrize(
    ("state", "code"),
    [("running", 0), ("stopped", 1), ("never_started", 1), ("not_answering", 2)],
)
def test_the_status_is_read_whatever_its_exit(
    stand_in: StandIn, state: str, code: int
) -> None:
    inbox(stand_in, state, code)
    found = stand_in.adapter().status()
    assert (found.state, found.running) == (state, state == "running")


def test_a_status_with_another_exit_is_a_fault(stand_in: StandIn) -> None:
    stand_in.play({STATUS: {"err": "Segmentation fault", "code": 139}})
    with pytest.raises(Unanswered) as raised:
        stand_in.adapter().status()
    assert "exited 139" in str(raised.value)


def test_a_message_to_a_task_s_thread_gives_its_ids_and_names_the_thread(
    stand_in: StandIn,
) -> None:
    inbox(stand_in, "running", 0, **{"inbox call": SENT})
    port = stand_in.adapter()
    sent = port.send(Message(thread="lem plannotator-port", body="Which one?"))
    assert (sent.message_id, sent.thread_id) == ("msg_1", "msg_0")
    assert [call["args"] for call in stand_in.calls()] == [
        ["inbox", "status", "--json"],
        ["inbox", "call", "send_message", "-"],
    ]
    assert given_of(stand_in, 1) == {
        "thread": "lem plannotator-port",
        "body": "Which one?",
        "project_path": str(port.checkout),
    }


def test_a_send_names_no_session_and_the_session_the_shell_names_reaches_the_program(
    stand_in: StandIn,
) -> None:
    inbox(stand_in, "running", 0, **{"inbox call": SENT})
    tag = "claude-code:11111111-2222-4333-8444-555555555555"
    port = stand_in.adapter(PLANNOTATOR_SESSION_TAG=tag)
    message = Message(
        thread="export-notes-in-order",
        body="# Q\n",
        supersedes=("msg_1/q-1",),
        attachments=("/abs/criteria.md",),
        idempotency_key="lem-export-notes-in-order-q1",
    )
    sent = port.send(message)
    assert [(one.key, one.prompt) for one in sent.questions] == [("q-1", "Which?")]
    assert sent.replayed is False
    call = stand_in.calls()[1]
    # No `--session`: the Inbox files the message under the session the shell names
    # (`plannotator inbox call --help`).
    assert call["args"] == ["inbox", "call", "send_message", "-"]
    environ = call["environ"]
    assert isinstance(environ, dict)
    assert environ["PLANNOTATOR_SESSION_TAG"] == tag
    assert given_of(stand_in, 1) == {
        "thread": "export-notes-in-order",
        "body": "# Q\n",
        "supersedes": ["msg_1/q-1"],
        "attachments": ["/abs/criteria.md"],
        "idempotency_key": "lem-export-notes-in-order-q1",
        "project_path": str(port.checkout),
    }


def test_a_reply_names_its_thread_and_the_message_it_answers(
    stand_in: StandIn,
) -> None:
    inbox(stand_in, "running", 0, **{"inbox call": SENT})
    message = Message(thread="lem plannotator-port", body="B it is.", reply_to="msg_1")
    stand_in.adapter().send(message)
    given = given_of(stand_in, 1)
    assert (given["thread"], given["reply_to"]) == ("lem plannotator-port", "msg_1")


def test_a_thread_is_read_whole_with_its_messages(stand_in: StandIn) -> None:
    inbox(stand_in, "running", 0, **{"inbox call": THREAD})
    thread = stand_in.adapter().thread("msg_0")
    assert [one.body for one in thread.messages] == ["Which one?", "B"]
    # `format: "full"` gives every message as its record; with no format, the Inbox gives the
    # newest six in `messages` and the older ones as lines in `earlier`, which Lem does not read
    # (`plannotator inbox --help`, read_thread, 0.29.17).
    assert given_of(stand_in, 1) == {"thread_id": "msg_0", "format": "full"}


def test_a_card_made_for_a_task_gives_its_id_and_column(stand_in: StandIn) -> None:
    inbox(stand_in, "running", 0, **{"card create": CARD})
    port = stand_in.adapter()
    card = port.create(
        NewCard(title="Plannotator port", column="in_progress", say="building")
    )
    assert (card.id, card.column) == ("crd_1", "in_progress")
    assert stand_in.calls()[1]["args"] == [
        "card",
        "create",
        "Plannotator port",
        "--column",
        "in_progress",
        "--say",
        "building",
        "--project",
        str(port.checkout),
        "--json",
    ]


def test_a_card_moves_takes_a_line_and_is_listed(stand_in: StandIn) -> None:
    plays = {"card move": CARD, "card say": CARD, "card list": CARDS}
    inbox(stand_in, "running", 0, **plays)
    port = stand_in.adapter()
    assert port.move("crd_1", "in_review", None).id == "crd_1"
    assert port.say("crd_1", "waits for the owner").id == "crd_1"
    assert port.cards().total == 1
    args = [call["args"] for call in stand_in.calls()][1::2]
    project = str(port.checkout)
    assert args == [
        ["card", "move", "crd_1", "in_review", "--project", project, "--json"],
        ["card", "say", "crd_1", "waits for the owner", "--project", project, "--json"],
        ["card", "list", "--project", project, "--json"],
    ]


def test_the_board_switch_is_read(stand_in: StandIn) -> None:
    inbox(stand_in, "running", 0, **{"inbox capability": CAPABILITIES})
    assert stand_in.adapter().capabilities().capabilities.board.on


@pytest.mark.parametrize(
    ("state", "code"), [("stopped", 1), ("never_started", 1), ("not_answering", 2)]
)
def test_a_call_when_no_inbox_runs_is_a_refusal_that_names_the_inbox_and_runs_nothing(
    stand_in: StandIn, state: str, code: int
) -> None:
    inbox(stand_in, state, code, **{"inbox call": SENT, "card create": CARD})
    port: PlannotatorCli = stand_in.adapter()
    calls = (
        lambda: port.send(Message(thread="lem plannotator-port", body="Which one?")),
        lambda: port.thread("msg_0"),
        lambda: port.create(NewCard(title="Plannotator port")),
        lambda: port.move("crd_1", "done", None),
        lambda: port.say("crd_1", "waits for the owner"),
        port.cards,
        port.capabilities,
    )
    for asked in calls:
        with pytest.raises(Refusal) as refused:
            asked()
        assert refused.value.code == "plannotator-no-inbox"
        assert "the Plannotator Inbox does not run" in refused.value.why
        assert "plannotator inbox --open" in refused.value.fix
    status = ["inbox", "status", "--json"]
    assert [call["args"] for call in stand_in.calls()] == [status] * len(calls)


def test_a_board_that_is_off_is_plannotator_s_refusal_with_its_fix(
    stand_in: StandIn,
) -> None:
    refusal = "board_off: The Board is off. Turn it on in Settings.\n"
    stand_in.play(
        {
            STATUS: {"out": status_of("running")},
            "card create": {"err": refusal, "code": 1},
        }
    )
    with pytest.raises(Refusal) as refused:
        stand_in.adapter().create(NewCard(title="Plannotator port"))
    assert refused.value.code == "plannotator-board_off"
    assert "The Board is off" in refused.value.why
    assert "Capabilities" in refused.value.fix


def test_a_receipt_with_a_renamed_key_fails_and_names_it(stand_in: StandIn) -> None:
    renamed = SENT.replace('"message_id"', '"id"')
    inbox(stand_in, "running", 0, **{"inbox call": renamed})
    with pytest.raises(Unanswered) as raised:
        stand_in.adapter().send(Message(thread="lem plannotator-port", body="x"))
    assert "`message_id`" in str(raised.value)
    assert "plannotator inbox call send_message" in str(raised.value)
