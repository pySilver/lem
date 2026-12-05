"""The board server's look at the Inbox takes the owner's notes on the night's told file back
into the proposals' items (the plan of 2026-12-05, task 6; criterion 8, and the task's decisions
13 and 19): by the thread's id, through the Inbox at its local address, after the night's
session has closed; a quiet repository takes them too; a note on a gone item is one line in the
server's log; and the step's fault leaves the look's merge questions to go on."""

import json
import logging
from datetime import UTC, date, datetime, timedelta, timezone
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import inbox
from lem.addons.inbox import notes
from lem.addons.inbox import workspace as inbox_workspace
from lem.addons.inbox.messages import Door
from lem.addons.inbox.records import Record as InboxRecord
from lem.addons.inbox.week import Local
from lem.addons.proposals import dropping, note_items
from lem.ports.plannotator_list import ThreadList
from lem.ports.plannotator_threads import ThreadRead
from lem.store import tasks
from unit.addons.flow.told import (
    AGE,
    FETCH,
    SECOND,
    SPLIT,
    THIRD,
    comment,
    line_of,
    noted_on_second,
    reply,
    thread_of,
    told_night,
    words_at,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.app.owner import looking

ZONE = timezone(timedelta(hours=1))
MORNING = datetime(2026, 12, 8, 9, 0, tzinfo=ZONE)
TODAY = date(2026, 12, 8)
OPEN = Door(running=True, url="http://127.0.0.1:19080")


class Inbox:
    """The owner's Inbox at its local address, which answers `read_thread` from the fake's
    threads and keeps each thread it was asked for; the list of the threads, which the look of
    the owner's words asks for at each look, it answers from the fake too."""

    def __init__(self, threads: FakePlannotator) -> None:
        self.threads = threads
        self.asked: list[dict[str, object]] = []

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(inbox.answering(self.answer))

    def answer(self, request: httpx.Request) -> httpx.Response:
        call = json.loads(request.content)["params"]
        assert call["name"] == "read_thread"
        given = call["arguments"]
        if "thread_id" not in given:
            rows = ThreadList(threads=self.threads.listed(int(given["limit"])))
            listed = {"structuredContent": msgspec.to_builtins(rows)}
            return httpx.Response(
                200, json={"jsonrpc": "2.0", "id": 1, "result": listed}
            )
        self.asked.append(given)
        found = ThreadRead(thread=self.threads.thread(given["thread_id"]))
        result = {"structuredContent": msgspec.to_builtins(found)}
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": result})


@pytest.fixture(autouse=True)
def door_open(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(notes.door, "status", lambda: OPEN)


def test_criterion_8_the_look_takes_his_note_after_the_night_s_session_closed(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    owners = told_night(where.checkout, where.state)
    reply_id = noted_on_second(where.state, owners)
    asked = Inbox(owners)

    assert notes.step(where, TODAY, asked.transport()) is None

    assert asked.asked == [
        {
            "thread_id": thread_of(owners),
            "format": "full",
            "project_path": str(where.checkout),
        }
    ]
    text = (where.state / "backlog" / FETCH).read_text(encoding="utf-8")
    (note,) = note_items.notes_in(text)
    assert (note.proposal, note.reply, note.text, note.day) == (
        SECOND,
        reply_id,
        SPLIT,
        TODAY,
    )
    assert tasks.every(where.state) == ()


def test_a_note_on_a_dropped_item_is_one_line_in_the_server_s_log(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    where = workspace(tmp_path / "repo")
    owners = told_night(where.checkout, where.state)
    dropping.dropped(where, f".lem/state/backlog/{AGE}", TODAY)
    third = line_of(where.state, THIRD, "Verdict:")
    body = reply(comment(1, third, words_at(where.state, third), "keep this one"))
    reply_id = owners.owner_reply(thread_of(owners), body)
    asked = Inbox(owners)

    with caplog.at_level(logging.WARNING, logger=notes.__name__):
        assert notes.step(where, TODAY, asked.transport()) is None
        assert notes.step(where, TODAY, asked.transport()) is None

    assert [one.getMessage() for one in caplog.records] == [
        (
            f"lem serve: the owner's notes of repo: note 1 of the reply {reply_id}: the item "
            f"of {THIRD} is gone (dropped, or landed)"
        )
    ]


def test_with_nothing_told_or_no_inbox_that_runs_the_look_calls_no_inbox(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = workspace(tmp_path / "repo")

    def unasked() -> Door:
        raise AssertionError("no Inbox is asked")

    monkeypatch.setattr(notes.door, "status", unasked)
    assert notes.step(where, TODAY) is None
    owners = told_night(where.checkout, where.state)
    noted_on_second(where.state, owners)
    monkeypatch.setattr(notes.door, "status", lambda: Door(why="not running"))
    assert notes.step(where, TODAY) is None
    assert "## The owner's notes" not in (where.state / "backlog" / FETCH).read_text()


def test_a_notes_fault_is_the_looks_problem_and_the_merge_questions_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Decision 19: the owner's reply is in a form Lem does not read; the look still reaches
    the merge question of the open task, its record names the notes' fault, and the server's
    log has the fault once while it stays the same."""
    from unit.landing.merges import opened
    from unit.task.spaces import SETTINGS

    where = workspace(tmp_path / "repo", SETTINGS + 'land = "owner"\n')
    owners = told_night(where.checkout, where.state)
    reply_id = owners.owner_reply(
        thread_of(owners), reply("### 1. A note in a new form\n> hm\n")
    )
    tasks.create(where.state, opened())
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    handed: list[looking.Looked] = []

    def reconciled(_called: object, seen: looking.Looked, *_: object) -> InboxRecord:
        handed.append(seen)
        return InboxRecord(problem="the Inbox did not answer")

    monkeypatch.setattr(inbox_workspace.reconcile, "looked", reconciled)
    local = Local(host="macbook", at=MORNING)
    now = MORNING.astimezone(UTC)
    link = "https://board.test.invalid"
    transport = Inbox(owners).transport()
    with caplog.at_level(logging.WARNING, logger=notes.__name__):
        found = inbox_workspace.tick(where, now, link, transport, local=local)
        again = inbox_workspace.tick(where, now, link, transport, local=local)
    assert len(handed) == 2
    assert found == again
    assert found.problem is not None
    own, fault = found.problem.split("; ", 1)
    assert own == "the Inbox did not answer"
    assert fault.startswith(
        f"the owner's notes of repo failed: the reply {reply_id} in the thread of "
        "night-2026-12-06-1.md: the owner's reply holds a note on an attached file in a form "
        "Lem does not read"
    )
    assert [one.getMessage() for one in caplog.records] == [f"lem serve: {fault}"]
