"""The owner's note on the criteria, sent in his Inbox before his "go alone" of Lem 0.4.26, stays
for the task's session, and the task goes on alone with the criteria his note asks for; after the
session's approval without him, no question of the old criteria waits in his Inbox (criteria 1 and
3 of `docs/plans/2026-12-06-criteria-note-survives-go-alone.md`, task 1; question 6 of the plan
talk of `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`). This release has no
"go alone", so each case writes the record as that word of 0.4.26 left it, with the criteria's
question still open, as 0.4.26 left it under his note (`alone_world.worded_before`).

A talk's criteria wait in the session and never reach his Inbox (the owner's ruling of
2026-12-05, `docs/plans/2026-12-05-one-question-one-place.md`). So each case builds a criteria
question that is in his Inbox as an older Lem sent it: the criteria of a request somebody else
wrote, as the "busy" of Lem 0.4.26 put them there, or a criteria ask of the owner's own request
as Lem 0.4.23 sent it; each reads as one of the Inbox."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.asks import criteria_put, put, recorded, send, took_inbox
from lem.app.asks import inbox as inboxes
from lem.app.criteria import (
    answer_no,
    answer_yes,
    approve,
    change,
    persona,
)
from lem.cli.criteria import approve as approve_command
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import digest, reads
from lem.model.criteria.read import sheet_of
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.approvals import Approval
from lem.records.asks import Sender
from lem.records.decisions import Taken
from lem.records.task import Shape
from lem.store import places, tasks
from unit.asks import world as asks
from unit.owner import alone_world
from unit.owner.alone_world import SLUG

if TYPE_CHECKING:
    from pathlib import Path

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
    """The criteria of export-notes, a request somebody else wrote, wait for his yes in his
    Inbox, as the "busy" of Lem 0.4.26 asked them there."""
    return asked_before(found, text, shape=asks.SOMEONE)


def asked_before(found: World, text: str = EVERY_ROW, **fields: object) -> Ask:
    """The criteria of export-notes, the owner's own request unless `fields` say otherwise,
    wait for his yes, asked as an older Lem asked them: written, then sent to his Inbox. Today
    the same put keeps them in the session, a talk's place; the ask moved to the Inbox reads
    as one of the Inbox, and the send writes its receipt."""
    asks.criteria_task(found.checkout, text, asks.CRITERIA, **fields)
    asks.put_criteria(found.checkout, SLUG, asks.SESSION, found.inbox)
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


# ---- criterion 1: his note before his "go alone" of Lem 0.4.26 ----


def test_go_alone_keeps_his_no_with_a_note_for_the_session_which_changes_the_criteria(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """His No with a note, then go alone: the note stays for the session. Its criteria question is
    in his Inbox as the criteria of a request somebody else wrote under his "busy" of Lem 0.4.26: a
    talk's criteria wait in the session (the owner's ruling of 2026-12-05)."""
    ask = asked(shop)
    reply = answered(shop, "No", NOTE)
    shop.worded("alone")
    assert states(shop) == ["open"]
    assert shop.inbox.states["msg_1/q-1"] == "sent"
    assert withdrawals(shop) == []
    assert reply in listed(shop)
    assert his_words(shop, reply) == [NOTE]
    made = the_sessions_path(shop, ask, monkeypatch)
    ends_with_his_criteria(shop, made)
    assert reply not in listed(shop)


# ---- criterion 3: no question of the old criteria waits ----


def test_a_direction_with_no_pick_is_closed_by_the_approval_without_him(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The approval without him closes a direction with no pick. Its criteria question is in his
    Inbox as the criteria of a request somebody else wrote under his "busy" of Lem 0.4.26: a talk's
    criteria wait in the session (the owner's ruling of 2026-12-05)."""
    asked(shop)
    reply = answered(shop, None, DIRECTION)
    shop.worded("alone")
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
    criteria of a request somebody else wrote under his "busy" of Lem 0.4.26: a talk's criteria wait
    in the session (the owner's ruling of 2026-12-05)."""
    ask = asked(shop)
    reply = answered(shop, "Yes", DIRECTION)
    shop.worded("alone")
    assert reply in listed(shop)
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
    """A note on the fast track ends in the changed criterion. Its criteria question is in his Inbox
    as the criteria of a request somebody else wrote under his "busy" of Lem 0.4.26: a talk's
    criteria wait in the session (the owner's ruling of 2026-12-05)."""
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
    shop.worded("alone")
    assert states(shop) == ["open"]
    assert reply in listed(shop)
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
    question is in his Inbox as the criteria of a request somebody else wrote under his "busy" of
    Lem 0.4.26: a talk's criteria wait in the session (the owner's ruling of 2026-12-05)."""
    asked(shop)
    answered(shop, None, DIRECTION)
    shop.worded("alone")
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


# ---- criterion 6 of the one contract: such a task goes on autonomous ----


QUESTION = """# The order of the rows

:::question
Do archived rows come last?

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""


def test_a_task_that_went_alone_on_0_4_26_with_his_note_open_asks_nothing_and_takes_no_pick(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 6 of `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`: a task
    he sent alone on Lem 0.4.26 with his note on the criteria open at the update goes on
    autonomous. A question of its session is refused with nothing sent or written, and no option
    is taken for him; his note goes into the criteria first; and the approval without him
    withdraws the criteria's ask in its own write. Its criteria question is in his Inbox as the
    criteria of a request somebody else wrote under his "busy" of Lem 0.4.26."""
    asked(shop)
    reply = answered(shop, None, DIRECTION)
    shop.worded("alone")
    before = shop.read()
    sent = len(shop.inbox.messages)
    path = asks.ask_file(shop.checkout.parent / "session", QUESTION)
    with pytest.raises(Refusal) as caught:
        put.put(
            shop.checkout,
            SLUG,
            recorded.Asked(path=path, claude=asks.SESSION),
            shop.inbox,
        )
    assert caught.value.code == "autonomous"
    after = shop.read()
    assert (after.revision, after.task.asks) == (before.revision, before.task.asks)
    assert len(shop.inbox.messages) == sent
    assert his_words(shop, reply) == [DIRECTION]
    read_of(shop, EVERY_ROW)
    made = approved_alone(shop, monkeypatch)
    assert isinstance(made, Approval)
    assert made.by == "alone"
    assert states(shop) == ["withdrawn"]
    assert withdrawals(shop) == [ALONE_LINE]
    taken = [one for one in shop.read().task.decisions if isinstance(one, Taken)]
    assert [one.by for one in taken] == ["owner"]
