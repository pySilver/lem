"""The owner's note on the criteria, sent in his Inbox before "go alone" or "busy", stays for the
task's session, and the task goes on alone with the criteria his note asks for; after the
session's approval without him, no question of the old criteria waits in his Inbox (criteria 1,
2 and 3 of `docs/plans/2026-12-06-criteria-note-survives-go-alone.md`, task 1).

A talk's criteria wait in the session and never reach his Inbox (the owner's ruling of
2026-12-05, `docs/plans/2026-12-05-one-question-one-place.md`). So each case builds a criteria
question that is in his Inbox: the criteria of a request somebody else wrote, which wait for his
yes there under his "busy", or, for "busy" itself, a criteria ask of the owner's own request as
Lem 0.4.23 sent it, which reads as one of the Inbox."""

import os
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.asks import criteria_put, send, took_inbox
from lem.app.asks import inbox as inboxes
from lem.app.criteria import (
    answer_no,
    answer_yes,
    approve,
    change,
    persona,
)
from lem.app.owner import busy, busy_repos
from lem.app.tasks import alone_acts
from lem.board import workspaces
from lem.cli.criteria import approve as approve_command
from lem.kernel import clock, paths
from lem.kernel.errors import Refusal
from lem.model.criteria import digest, reads
from lem.model.criteria.read import sheet_of
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.approvals import Approval
from lem.records.asks import Sender
from lem.records.busy import Busy
from lem.records.task import Shape
from lem.store import places, tasks
from unit.asks import world as asks
from unit.owner import alone_world
from unit.owner.alone_world import SLUG

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from lem.records.asks import Ask
    from unit.owner.alone_world import World

NOTE = "Exclude archived rows"
DIRECTION = "Use tomlkit"
EIGHT = datetime(2026, 12, 6, 8, 0, tzinfo=UTC)
EVERY_ROW = """## Acceptance criteria

Size: full, because the export of notes changes which rows it takes.

1. The export of notes takes every row: an export of 3 notes, 1 of them archived, holds 3 rows.
"""
NO_ARCHIVED = """## Acceptance criteria

Size: full, because the export of notes changes which rows it takes.

1. The export of notes leaves out archived rows: an export of 3 notes, 1 of them archived,
   holds 2 rows.
"""
SMALL_EVERY_ROW = """## Acceptance criteria

Size: small, because it is one rule of the export.

1. The export of notes takes every row.
"""
SMALL_NO_ARCHIVED = """## Acceptance criteria

Size: small, because it is one rule of the export.

1. The export of notes leaves out archived rows.
"""
ALONE_LINE = "No longer asked: the criteria were approved without you"
TICKET = Shape(type="feat", why="a ticket", track="small", someone_else=True)


def asked(found: World, text: str = EVERY_ROW) -> Ask:
    """The criteria of export-notes, a request somebody else wrote, wait for his yes under his
    "busy", asked in his Inbox: under "busy" that task is no talk."""
    asks.inbox_criteria_task(found.checkout, text)
    criteria_put.put(found.checkout, SLUG, asks.SESSION, found.inbox)
    return found.read().task.asks[-1]


def asked_before(found: World) -> Ask:
    """The criteria of export-notes, the owner's own request, wait for his yes, asked as Lem
    0.4.23 asked them: written, then sent to his Inbox. Today the same put keeps them in the
    session, a talk's place; an ask of 0.4.23, which keeps no place, reads as one of the
    Inbox, and the send writes its receipt."""
    asks.criteria_task(found.checkout, EVERY_ROW)
    criteria_put.put(found.checkout, SLUG, asks.SESSION, found.inbox)
    state = found.checkout / places.STATE
    record = found.read()
    *before, kept = record.task.asks
    assert kept.place == "session"
    old = msgspec.structs.replace(kept, place="inbox")
    tasks.update(
        state,
        SLUG,
        lambda now: msgspec.structs.replace(
            now, task=msgspec.structs.replace(now.task, asks=(*before, old))
        ),
        record.revision,
    )
    sender = Sender(by="session", claude=asks.SESSION)
    return send.sent(found.inbox, (state, SLUG), old, sender, clock.now())


@pytest.fixture
def shop(tmp_path: Path) -> World:
    """A workspace for export-notes-in-order, with its own fake Inbox."""
    return alone_world.world_of(tmp_path / "shop")


def answered(found: World, pick: str | None, note: str) -> str:
    """His answer to the criteria's question in his Inbox: his pick with his note on it, or
    with no pick his note in a reply; the reply's id."""
    if pick is None:
        return found.inbox.owner_reply("msg_1", note)
    answer = ThreadAnswer(selected=(pick,), note=note)
    return found.inbox.owner_answers(
        "msg_1", {"msg_1/q-1": answer}, "Answered 1 question."
    )


def line(reply: str) -> str:
    return (
        "the owner's note on the criteria waits for the session: "
        f"lem ask took {SLUG} --inbox {reply} gives his words"
    )


def states(found: World) -> list[str]:
    return [one.state for ask in found.read().task.asks for one in ask.questions]


def withdrawals(found: World) -> list[str]:
    return [message.body for _, message in found.inbox.messages if message.supersedes]


def withdrew_the_old_question(found: World) -> bool:
    """Whether a message in his Inbox withdrew the old criteria's question: one he answered
    keeps its state there, and the withdrawal names it."""
    return any("msg_1/q-1" in message.supersedes for _, message in found.inbox.messages)


def his_words(found: World, reply: str) -> list[str]:
    """`lem ask took SLUG --inbox REPLY`: his words in `notes`."""
    took = took_inbox.took(found.checkout, SLUG, reply, found.inbox)
    assert took.criteria is not None
    assert took.criteria.reading == "note"
    return [one.words for one in took.notes]


def listed(found: World) -> list[str]:
    """The ids of his replies that `lem ask show SLUG` lists."""
    return [one.id for one in asks.show_asks(found.checkout, found.inbox).replies]


def read_of(found: World, text: str) -> None:
    """The personas' read of the criteria `text`, ended with two answers."""
    sheet = sheet_of(text, "criteria.md")
    persona.noted(
        found.checkout,
        SLUG,
        ("done", "lem"),
        reads.Found(
            asked=2,
            answered=2,
            families=("opus",),
            criteria=len(sheet.criteria),
            flagged=0,
            digest=digest.of_texts(sheet.size, sheet.criteria),
        ),
    )


def sheet_path(found: World) -> Path:
    return places.task_folder(found.checkout / places.STATE, SLUG) / "criteria.md"


def changed_file(found: World, text: str) -> Path:
    """The session's file of the changed criteria, outside the task's folder."""
    path = found.checkout.parent / "session" / "criteria-change.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def approved_alone(
    found: World, monkeypatch: pytest.MonkeyPatch
) -> Approval | answer_yes.YesTaken:
    """`lem criteria approve SLUG --file FILE --alone`, with the task's `criteria.md`, as Click
    gives its words to the command, with the fake Inbox bound."""
    given = {
        "slug": SLUG,
        "path": str(sheet_path(found)),
        "small": False,
        "read": False,
        "alone": True,
        "shown": None,
        "question": None,
        "source": None,
    }
    assert approve_command.wrong(given) is None
    monkeypatch.setattr(inboxes, "bound", lambda folder, environ: found.inbox)
    monkeypatch.chdir(found.checkout)
    return approve_command.run(msgspec.convert(given, approve_command.Call))


def the_sessions_path(
    found: World, ask: Ask, monkeypatch: pytest.MonkeyPatch
) -> Approval:
    """The session reads his note as his No: `lem criteria change --typed --question`, the
    changed criteria by `lem criteria change --file`, the personas' read of them, and the
    approval without him."""
    assert ask.criteria is not None
    given = (ask.criteria.question, "inbox")
    answer_no.taken(found.checkout, SLUG, NOTE, given, found.inbox)
    change.changed(found.checkout, SLUG, changed_file(found, NO_ARCHIVED), NOTE)
    read_of(found, NO_ARCHIVED)
    made = approved_alone(found, monkeypatch)
    assert isinstance(made, Approval)
    return made


def ends_with_his_criteria(found: World, made: Approval) -> None:
    """The approval holds the criterion that leaves out archived rows, no criteria's question
    waits in the record, and the old question is withdrawn in his Inbox."""
    (criterion,) = made.criteria
    assert "leaves out archived rows" in criterion.text
    assert made.by == "alone"
    task = found.read().task
    assert task.criteria.approvals[-1].number == made.number
    assert task.hold is None
    assert "open" not in states(found)
    assert withdrew_the_old_question(found)


def owner_home() -> Path:
    return paths.home(os.environ)


def said_busy(found: World) -> busy_repos.Swept:
    """His "busy" at eight on the machine whose board shows the shop."""
    workspaces.changed(owner_home(), str(found.checkout), add=True)
    heard = msgspec.convert({"word": "busy", "at": EIGHT, "machine": "macbook"}, Busy)

    def bind(_folder: Path) -> Reach:
        return found.reach

    (swept,) = busy.busied(owner_home(), (found.checkout,), heard, bind).repositories
    return swept


def owed_again(found: World) -> busy_repos.Swept:
    """The same "busy" of eight, heard again at a later look of the joined machines."""
    heard = msgspec.convert({"word": "busy", "at": EIGHT, "machine": "macbook"}, Busy)
    return busy_repos.owed(
        found.checkout, lambda _folder: found.reach, heard, owner_home()
    )


# ---- criterion 1: "go alone" ----


def test_go_alone_keeps_his_no_with_a_note_for_the_session_which_changes_the_criteria(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """His No with a note, then go alone: the note stays for the session. Its criteria question
    is in his Inbox as the criteria of a request somebody else wrote under his "busy": a talk's
    criteria wait in the session (the owner's ruling of 2026-12-05)."""
    ask = asked(shop)
    reply = answered(shop, "No", NOTE)
    (went,) = shop.said("alone").tasks
    assert went.changed
    assert went.criteria == line(reply)
    assert went.picks == ()
    assert states(shop) == ["open"]
    assert shop.inbox.states["msg_1/q-1"] == "sent"
    assert withdrawals(shop) == []
    assert reply in listed(shop)
    assert his_words(shop, reply) == [NOTE]
    made = the_sessions_path(shop, ask, monkeypatch)
    ends_with_his_criteria(shop, made)
    assert reply not in listed(shop)


# ---- criterion 2: "busy" ----


def test_busy_keeps_his_no_with_a_note_for_the_session_which_changes_the_criteria(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """His No with a note, then busy: the note stays for the session. Its criteria question is
    in his Inbox as Lem 0.4.23 sent the criteria of the owner's own request: a talk's criteria
    wait in the session today (the owner's ruling of 2026-12-05)."""
    ask = asked_before(shop)
    reply = answered(shop, "No", NOTE)
    swept = said_busy(shop)
    (went,) = swept.went
    assert went.criteria == line(reply)
    assert states(shop) == ["open"]
    assert withdrawals(shop) == []
    assert his_words(shop, reply) == [NOTE]
    made = the_sessions_path(shop, ask, monkeypatch)
    ends_with_his_criteria(shop, made)


def test_busy_heard_again_takes_the_criteria_after_a_first_sweep_his_inbox_did_not_answer(
    shop: World,
) -> None:
    """Busy heard again takes the criteria that a first sweep left. Its criteria question is in
    his Inbox as Lem 0.4.23 sent the criteria of the owner's own request: a talk's criteria wait
    in the session today (the owner's ruling of 2026-12-05)."""
    asked_before(shop)
    shop.inbox.inbox_runs = False
    (left,) = said_busy(shop).left
    assert "Inbox does not run" in left
    assert states(shop) == ["open"]
    shop.inbox.inbox_runs = True
    (went,) = owed_again(shop).went
    assert went.criteria is None
    assert states(shop) == ["withdrawn"]
    assert withdrawals(shop) == ["No longer asked: you are busy"]


def test_busy_heard_again_over_his_note_leaves_the_criteria_open_and_writes_nothing(
    shop: World,
) -> None:
    """Busy heard again over his note writes nothing. Its criteria question is in his Inbox as
    Lem 0.4.23 sent the criteria of the owner's own request: a talk's criteria wait in the
    session today (the owner's ruling of 2026-12-05)."""
    asked_before(shop)
    shop.inbox.inbox_runs = False
    said_busy(shop)
    reply = answered(shop, "No", NOTE)
    shop.inbox.inbox_runs = True
    before = shop.read()
    (went,) = owed_again(shop).went
    assert (went.changed, went.woke, went.criteria) == (False, False, line(reply))
    assert shop.read() == before
    assert states(shop) == ["open"]
    assert withdrawals(shop) == []


# ---- criterion 3: no question of the old criteria waits ----


def test_a_direction_with_no_pick_is_closed_by_the_approval_without_him(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The approval without him closes a direction with no pick. Its criteria question is in his
    Inbox as the criteria of a request somebody else wrote under his "busy": a talk's criteria
    wait in the session (the owner's ruling of 2026-12-05)."""
    asked(shop)
    reply = answered(shop, None, DIRECTION)
    (went,) = shop.said("alone").tasks
    assert went.criteria == line(reply)
    assert his_words(shop, reply) == [DIRECTION]
    assert reply in listed(shop)
    read_of(shop, EVERY_ROW)
    made = approved_alone(shop, monkeypatch)
    assert isinstance(made, Approval)
    assert made.by == "alone"
    assert "open" not in states(shop)
    assert withdrawals(shop) == [ALONE_LINE]
    assert shop.inbox.states["msg_1/q-1"] == "superseded"
    assert reply not in listed(shop)


def test_a_direction_with_his_yes_stays_his_own_yes_after_go_alone(
    shop: World,
) -> None:
    """A direction with his Yes stays his own yes. Its criteria question is in his Inbox as the
    criteria of a request somebody else wrote under his "busy": a talk's criteria wait in the
    session (the owner's ruling of 2026-12-05)."""
    ask = asked(shop)
    reply = answered(shop, "Yes", DIRECTION)
    (went,) = shop.said("alone").tasks
    assert went.criteria == line(reply)
    assert ask.criteria is not None
    yes = approve.Asked(by="owner", shown=ask.criteria.shown)
    given = (ask.criteria.question, "inbox")
    said = answer_yes.taken(shop.checkout, SLUG, yes, given, shop.inbox)
    assert said.recorded
    task = shop.read().task
    assert task.criteria.approvals[-1].by == "owner"
    assert states(shop) == ["answered"]
    assert withdrew_the_old_question(shop)


def test_a_note_on_the_fast_track_of_a_ticket_ends_in_the_changed_criterion(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A note on the fast track ends in the changed criterion. Its criteria question is in his
    Inbox as the criteria of a request somebody else wrote under his "busy": a talk's criteria
    wait in the session (the owner's ruling of 2026-12-05)."""
    asks.inbox_criteria_task(shop.checkout, SMALL_EVERY_ROW)
    state = shop.checkout / places.STATE
    record = shop.read()
    tasks.update(
        state,
        SLUG,
        lambda now: msgspec.structs.replace(
            now, task=msgspec.structs.replace(now.task, shape=TICKET)
        ),
        record.revision,
    )
    criteria_put.put(shop.checkout, SLUG, asks.SESSION, shop.inbox)
    assert shop.read().task.asks[-1].kind == "line"
    reply = answered(shop, "No", NOTE)
    (went,) = shop.said("alone").tasks
    assert went.criteria == line(reply)
    assert states(shop) == ["open"]
    sheet_path(shop).write_text(SMALL_NO_ARCHIVED, encoding="utf-8")
    read_of(shop, SMALL_NO_ARCHIVED)
    made = approved_alone(shop, monkeypatch)
    assert isinstance(made, Approval)
    (criterion,) = made.criteria
    assert "leaves out archived rows" in criterion.text
    assert (made.by, made.size) == ("alone", "small")
    assert states(shop) == ["withdrawn"]
    assert withdrawals(shop) == [ALONE_LINE]


def test_an_approval_without_him_whose_withdrawal_fails_is_on_record_and_the_withdrawal_due(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed withdrawal leaves the approval on record and the withdrawal due. Its criteria
    question is in his Inbox as the criteria of a request somebody else wrote under his "busy":
    a talk's criteria wait in the session (the owner's ruling of 2026-12-05)."""
    asked(shop)
    answered(shop, None, DIRECTION)
    shop.said("alone")
    read_of(shop, EVERY_ROW)
    shop.inbox.inbox_runs = False
    with pytest.raises(Refusal) as caught:
        approved_alone(shop, monkeypatch)
    assert caught.value.code == "ask-effect-due"
    assert "approval 1" in caught.value.why
    assert "an effect the task's questions owe did not run" in caught.value.why
    task = shop.read().task
    assert [one.by for one in task.criteria.approvals] == ["alone"]
    assert states(shop) == ["withdrawn"]
    assert [one.body for ask in task.asks for one in ask.due] == [ALONE_LINE]


def test_the_line_of_his_note_names_lem_ask_show_when_no_reply_carries_it() -> None:
    assert alone_acts.criteria_line(SLUG, ()) == (
        "the owner's note on the criteria waits for the session: "
        f"lem ask show {SLUG} lists his reply"
    )


def test_no_note_on_the_criteria_withdraws_their_question_as_before(
    shop: World,
) -> None:
    """With no note, go alone withdraws the criteria question. Its criteria question is in his
    Inbox as the criteria of a request somebody else wrote under his "busy": a talk's criteria
    wait in the session (the owner's ruling of 2026-12-05)."""
    asked(shop)
    (went,) = shop.said("alone").tasks
    assert went.criteria is None
    assert states(shop) == ["withdrawn"]
    assert withdrawals(shop) == ["No longer asked: you said go alone"]
