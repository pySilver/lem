"""The Inbox of the Plannotator port, on a stand-in `plannotator`: each call reads the status
first, a message to a task's thread gives its ids, and a call when no Inbox runs is a refusal that
names the Inbox and runs nothing that could start one."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.adapters.plannotator_inbox import CALLER, callerless
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.ports.plannotator_inbox import Message
from unit.plannotator.stand_in import StandIn, status_of
from unit.plannotator.test_records import SENT, THREAD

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
    port.send(Message(thread="export-notes-in-order", body="# Q\n"))
    call = stand_in.calls()[1]
    # No `--session`: the Inbox files the message under the session the shell names
    # (`plannotator inbox call --help`).
    assert call["args"] == ["inbox", "call", "send_message", "-"]
    environ = call["environ"]
    assert isinstance(environ, dict)
    assert environ["PLANNOTATOR_SESSION_TAG"] == tag
    assert "session" not in given_of(stand_in, 1)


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


# read_thread with no id, as Plannotator's `inbox-mcp.ts` at `8c71100` prints it: a row of this
# computer, and one of another computer the Inbox is linked to, which has no `unread`.
LISTED = json.dumps(
    {
        "project": {"id": "p1", "name": "lem", "root": "/r"},
        "threads": [
            {
                "thread_id": "msg_0",
                "subject": "S",
                "thread_name": "export-notes-in-order",
                "section": "waiting",
                "message_count": 2,
                "questions": {"open": 0, "picked": 0, "prompt": None},
                "last_author": "person",
                "last_at": "2026-12-05T08:00:00.000Z",
                "last_person_at": "2026-12-05T08:00:00.000Z",
                "last_person_message_id": "msg_1",
                "unread": True,
            },
            {
                "thread_id": "msg_9",
                "subject": None,
                "thread_name": None,
                "section": "quiet",
                "message_count": 1,
                "questions": {"open": 0, "picked": 0, "prompt": None},
                "last_author": "agent",
                "last_at": "2026-12-05T07:00:00.000Z",
                "last_person_at": None,
                "last_person_message_id": None,
                "machine": {"name": "mini"},
            },
        ],
        "total": 2,
    }
)


def test_the_threads_of_any_session_are_listed_archived_ones_too_up_to_the_limit(
    stand_in: StandIn,
) -> None:
    inbox(stand_in, "running", 0, **{"inbox call": LISTED})
    rows = stand_in.adapter().listed(300)
    assert [
        (one.thread_id, one.last_person_message_id, one.unread) for one in rows
    ] == [
        ("msg_0", "msg_1", True),
        ("msg_9", None, False),
    ]
    assert rows[1].machine is not None
    given = given_of(stand_in, 1)
    assert given["asked_by"] == "anyone"
    assert given["include_resolved"] is True
    # The Inbox takes at most 100 rows (`max(100)`, `inbox-mcp.ts` at `8c71100`).
    assert given["limit"] == 100


def test_the_list_names_no_caller_so_no_thread_of_another_project_comes_with_it(
    stand_in: StandIn,
) -> None:
    inbox(stand_in, "running", 0, **{"inbox call": LISTED})
    tag = "claude-code:11111111-2222-4333-8444-555555555555"
    data = "/tmp/plannotator-data"
    port = stand_in.adapter(
        PLANNOTATOR_SESSION_TAG=tag,
        PLANNOTATOR_SESSION_PROJECT=f"claude-code:s1:{port_folder(stand_in)}",
        PLANNOTATOR_DATA_DIR=data,
    )
    port.listed(100)
    # With a caller, read_thread with no id adds each thread of any project the owner tagged
    # the caller in, and marks it `tagged_you`, a thread of this project too (Plannotator
    # 0.29.23, read in its program on 2026-12-07).
    environ = stand_in.calls()[1]["environ"]
    assert environ == {"PLANNOTATOR_DATA_DIR": data}


def test_a_call_with_no_caller_keeps_every_variable_but_those_that_name_one() -> None:
    environ = {
        "PATH": "/usr/bin",
        "CLAUDECODE": "1",
        "PLANNOTATOR_DATA_DIR": "/d",
        "PLANNOTATOR_PAIRING": "p",
        **dict.fromkeys(CALLER, "x"),
    }
    assert callerless(environ) == {
        "PATH": "/usr/bin",
        "CLAUDECODE": "1",
        "PLANNOTATOR_DATA_DIR": "/d",
        "PLANNOTATOR_PAIRING": "p",
    }


def port_folder(stand_in: StandIn) -> str:
    """The checkout the stand-in's adapter runs in."""
    return str(stand_in.root / "checkout")


@pytest.mark.parametrize(
    ("state", "code"), [("stopped", 1), ("never_started", 1), ("not_answering", 2)]
)
def test_a_call_when_no_inbox_runs_is_a_refusal_that_names_the_inbox_and_runs_nothing(
    stand_in: StandIn, state: str, code: int
) -> None:
    inbox(stand_in, state, code, **{"inbox call": SENT})
    port: PlannotatorCli = stand_in.adapter()
    calls = (
        lambda: port.send(Message(thread="lem plannotator-port", body="Which one?")),
        lambda: port.thread("msg_0"),
    )
    for asked in calls:
        with pytest.raises(Refusal) as refused:
            asked()
        assert refused.value.code == "plannotator-no-inbox"
        assert "the Plannotator Inbox does not run" in refused.value.why
        assert "plannotator inbox --open" in refused.value.fix
    status = ["inbox", "status", "--json"]
    assert [call["args"] for call in stand_in.calls()] == [status] * len(calls)


def test_a_refused_call_is_plannotator_s_refusal_with_its_code_and_words(
    stand_in: StandIn,
) -> None:
    refusal = (
        "idempotency_key_reused: This idempotency_key was already used for a different "
        "message.\n"
    )
    stand_in.play(
        {
            STATUS: {"out": status_of("running")},
            "inbox call": {"err": refusal, "code": 1},
        }
    )
    with pytest.raises(Refusal) as refused:
        stand_in.adapter().send(Message(thread="lem plannotator-port", body="x"))
    assert refused.value.code == "plannotator-idempotency_key_reused"
    assert "already used for a different message" in refused.value.why
    assert "plannotator inbox --help" in refused.value.fix


def test_a_receipt_with_a_renamed_key_fails_and_names_it(stand_in: StandIn) -> None:
    renamed = SENT.replace('"message_id"', '"id"')
    inbox(stand_in, "running", 0, **{"inbox call": renamed})
    with pytest.raises(Unanswered) as raised:
        stand_in.adapter().send(Message(thread="lem plannotator-port", body="x"))
    assert "`message_id`" in str(raised.value)
    assert "plannotator inbox call send_message" in str(raised.value)
