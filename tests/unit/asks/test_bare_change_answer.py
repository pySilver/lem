"""Criterion 2 of `docs/plans/2026-12-07-change-ask-five-gaps.md`: the ask of a change of the
owner's takes a bare Yes or No on a page as in his Inbox (`model/asks/bare_answer.py`). His words
beside his pick keep the question open for the session, with his pick named in the fault; a fault
of form (two picks of a question that takes one) comes first on both paths, so it never becomes
words the session may take (decision 9 of the task's record)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.app.asks import inbox_read, page_made, page_where, took_page
from lem.app.asks.change_put import Asking
from lem.app.asks.took_out import PageEnd, Took
from lem.app.criteria import approve
from lem.app.decisions import criterion
from lem.app.decisions.writing import updated
from lem.model.asks import made, reading, unread
from lem.model.decisions.criterion import Asked
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import (
    Author,
    ThreadAnswer,
    ThreadMessage,
    ThreadQuestion,
)
from lem.records.decisions import Breaker, Taken
from lem.store import places
from unit.asks import world as asks_world
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask, Question

SESSION = "11111111-2222-4333-8444-555555555555"
HELP = 2
KEY = "q-1"
REPLY = "msg_2"
# Criterion 2 of `world.FULL`, with the picture it shows, before and after his help changes it.
WAS = 'An order with no gift note has an empty cell, not the word "None".'
NOW = "An order with no gift note has an empty cell."
PICTURE = "![The row](media/row.png)"
CHANGE_ASK = """# The change of criterion 2 of gift-note

:::question
Before: A dash. After: An empty cell. Yes or No?

- [ ] Yes
- [ ] No
:::
"""


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A building task with approved criteria, its criterion 2 with a picture of the task's
    `media/`, stopped at breaker 1, which the owner's help, decision 2, settled; the change of
    criterion 2 waits for his Yes or No. Its picture makes the ask a page, the one way a page
    shows the ask of a change (`model/asks/kind.py`)."""
    found = world.workspace(tmp_path / "shop")
    world.task(found, status="building")
    criteria = world.FULL.replace(f"{WAS}\n", f"{WAS}\n   {PICTURE}\n")
    sheet = world.sheet(found, criteria)
    approve.approved(found, world.SLUG, approve.Asked(by="owner", path=sheet))
    picture = places.task_folder(found / places.STATE, world.SLUG) / "media" / "row.png"
    picture.parent.mkdir()
    picture.write_bytes(b"\x89PNG row")
    stopped = Breaker(
        id=1,
        at=world.EARLY,
        cause="criteria",
        what="The empty cell",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    helped = Taken(
        id=HELP,
        at=world.EARLY,
        what="The empty cell",
        chose="drop the word None from the criterion",
        why="his words",
        by="owner",
        breaker=1,
    )
    decided = (*world.read(found).task.decisions, stopped, helped)
    updated(
        found / places.STATE,
        world.SLUG,
        lambda record: replace(record, task=replace(record.task, decisions=decided)),
    )
    asked = Asked(
        how="changed",
        number=2,
        was=f"{WAS}\n{PICTURE}",
        now=f"{NOW}\n{PICTURE}",
        why="the owner's help on breaker 1",
        decision=HELP,
    )
    asking = Asking(typed=True, claude=SESSION)
    criterion.recorded(
        found, world.SLUG, asked, (asking, FakePlannotator(inbox_runs=False))
    )
    return found


def page_answer(checkout: Path, ask: Ask, *lines: str) -> Took:
    """His answer `lines` on the page that `ask` opens at the Mac, its heading the question as
    the page showed it."""
    fake = FakePlannotator(inbox_runs=False)
    where = page_where.where_of(checkout, world.SLUG)
    started = page_made.started(where, ask, fake, (False, False))
    (_, text, _) = fake.pages[-1]
    shown = text.splitlines()
    opener = next(index for index, line in enumerate(shown) if line.startswith(":::q"))
    prompt = shown[opener + 1]
    feedback = asks_world.feedback(asks_world.answer(1, prompt, *lines))
    end = PageEnd(
        ask=ask.id, page=started.page.number, end=Annotated(feedback=feedback)
    )
    return took_page.took(checkout, world.SLUG, end, fake)


def test_criterion_2_a_yes_with_a_note_against_it_on_a_page_records_no_answer(
    checkout: Path,
) -> None:
    """Steps 1 to 3: the question stays open, and the session gets his words with his pick."""
    (ask,) = world.read(checkout).task.asks
    took = page_answer(checkout, ask, "Answer: Yes", "Note: No, keep the old text")
    (question,) = world.read(checkout).task.asks[0].questions
    assert (question.state, question.answer) == ("open", None)
    assert took.recorded == ()
    (told,) = took.unread
    assert "'No, keep the old text'" in told
    assert "his pick 'Yes'" in told
    assert f'--typed "LABEL" --question {ask.id}/1' in told


def change_question() -> Question:
    """The one question of the ask of a change, with the key the Inbox gave it."""
    parsed = reading.read(CHANGE_ASK, "ask.md")
    (question,) = made.made(world.SLUG, 1, parsed, "line", MOMENT).questions
    return replace(question, key=KEY)


def message_of(answer: ThreadAnswer) -> ThreadMessage:
    """The ask's message in his Inbox, with his sent answer to its one question."""
    sent = ThreadQuestion(key=KEY, state="sent", answer=answer, sent_reply_id=REPLY)
    return ThreadMessage(
        id="msg_1",
        author=Author(kind="agent"),
        body="",
        reply_to=None,
        created_at=MOMENT,
        questions=(sent,),
    )


def test_criterion_2_a_yes_with_a_note_in_the_inbox_names_his_pick() -> None:
    answer = ThreadAnswer(selected=("Yes",), note="No, keep the old text")
    read = inbox_read.read_one(change_question(), message_of(answer), bare=True)
    assert read.picks == ()
    (fault,) = read.faults
    assert (fault.typed, fault.reply) == (unread.LABEL, REPLY)
    assert "his pick 'Yes'" in fault.why


def test_criterion_2_two_picks_with_his_words_in_the_inbox_are_a_fault_of_form() -> (
    None
):
    """Decision 9 of the task's record: `fault or worded`, so the session gets no `LABEL`
    line to take the option his words name."""
    answer = ThreadAnswer(selected=("Yes", "No"), note="Yes, fine")
    read = inbox_read.read_one(change_question(), message_of(answer), bare=True)
    assert read.picks == ()
    (fault,) = read.faults
    assert fault.typed is None
    assert "2 picks of a question that takes one" in fault.why
    assert unread.LABEL not in fault.told(world.SLUG, "q1-x")
