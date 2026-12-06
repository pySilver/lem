"""An ask of Lem 0.4.23 (`BEFORE`) after the update (criterion 8 of
`docs/plans/2026-12-05-one-question-one-place.md`): its record, which has no `place`, reads as an
ask of the Inbox, and the record the new code writes from it keeps each old key, its receipt,
its due withdrawal and its answer from the Inbox; a question of a talk that 0.4.23 sent to the
Inbox still waits there, and his reply closes the page of it that runs."""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.asks import taking, took_inbox, took_typed
from lem.app.asks.took_out import Typed
from lem.app.decisions.writing import updated
from lem.model.asks import kept
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.asks import Ask
from lem.store import places, tasks
from unit.asks import pages, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from unit.asks.pages import Pages


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


def old_ask() -> Ask:
    """The ask as Lem 0.4.23 wrote it, read by this release."""
    return msgspec.json.decode(msgspec.json.encode(world.OLD_ASK), type=Ask)


def written_ask(checkout: Path) -> dict[str, object]:
    """The task's one ask as its record holds it on disk."""
    raw = json.loads((world.folder_of(checkout) / tasks.RECORD).read_text())
    (written,) = raw["task"]["asks"]
    return written


def test_an_ask_of_the_release_before_reads_as_the_inboxes_and_keeps_each_old_key(
    checkout: Path,
) -> None:
    ask = old_ask()
    assert ask.place == "inbox"
    updated(checkout / places.STATE, world.SLUG, lambda found: kept.kept(found, ask))
    written = written_ask(checkout)
    assert world.keys_of(world.OLD_ASK) <= world.keys_of(written)
    assert "place" not in written
    again = world.ask_of(checkout)
    assert (again.place, again.receipt, again.due) == ("inbox", ask.receipt, ask.due)
    assert again.questions[0].answer is not None
    assert again.questions[0].answer.source == "inbox"


def test_an_ask_of_0_4_23_takes_one_step_and_its_record_keeps_each_old_key(
    checkout: Path,
) -> None:
    old = old_ask()
    state = checkout / places.STATE
    updated(state, world.SLUG, lambda found: kept.kept(found, old))
    ask = world.ask_of(checkout)
    typed_cell = Typed(question=f"{ask.id}/2", words="Yes")
    taking.wrote(
        state, world.SLUG, ask.id, took_typed.step_of(ask, typed_cell, world.SLUG)
    )
    assert world.keys_of(world.OLD_ASK) <= world.keys_of(written_ask(checkout))
    after = world.ask_of(checkout)
    assert (after.place, after.receipt, after.due[0]) == (
        "inbox",
        old.receipt,
        old.due[0],
    )
    first, second = after.questions
    assert first.answer is not None
    assert second.answer is not None
    assert (first.answer.source, second.answer.source) == ("inbox", "typed")
    assert after.pages[0].ended == "stopped"


def in_the_interview(record: Record) -> Record:
    """The record with the task back in its interview, a talk's wait."""
    return replace(record, task=replace(record.task, hold=world.INTERVIEW))


def test_his_inbox_reply_to_a_talks_question_0_4_23_sent_closes_its_page_that_runs(
    tmp_path: Path,
) -> None:
    """A talk's question that Lem 0.4.23 sent to the Inbox and opened as a page too: the ask
    goes to the Inbox while the task's wait is no talk, and the task is then in its
    interview, as that release left it."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    fake: Pages = pages.pages()
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", world.TWO_ASK))
    ask = world.ask_of(checkout)
    assert (ask.place, ask.receipt is not None) == ("inbox", True)
    updated(checkout / places.STATE, world.SLUG, in_the_interview)
    world.opened(checkout, ask)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("A",))}, "Answered 1 question."
    )
    took_inbox.took(checkout, world.SLUG, reply, fake)
    after = world.ask_of(checkout)
    (page,) = after.pages
    assert page.ended == "stopped"
    assert [one.pid for one in fake.stopped] == [page.pid]
    first = after.questions[0]
    assert first.answer is not None
    assert first.answer.source == "inbox"
