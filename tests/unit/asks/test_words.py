"""The owner's words with no pick on a choice question: Lem takes no pick from them by itself,
records no answer, and names them as `unread` with the line of `lem ask took --typed` that takes
them (criterion 2 of `docs/plans/2026-12-04-ask-answers-never-lost.md`); a page records what it
could read (decision 6), and a reply that carried his words stays unhandled while a question it
carried words for waits (decision 4)."""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import page_took, took_inbox, took_page, took_typed
from lem.app.asks.took_out import PageEnd, Took, Typed
from lem.kernel.errors import Refusal
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import ThreadAnswer
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask

# Each ask here goes to the task's Inbox thread: its wait is no talk (`world.inbox_task`, or the
# criteria of a request somebody else wrote under "busy"). A page laid on such an ask by hand
# (`world.opened`) is a record that only Lem 0.4.23 wrote, since `lem ask page` refuses an ask of
# the Inbox now: the cases that open one hold that record on purpose (criterion 8 of
# `docs/plans/2026-12-05-one-question-one-place.md`).

FORM = "Which export form?"
CELL = "Keep the empty cell?"
DAY = "Which date form?"
# Criterion 2: "Which export form?" with the options A, B and C, and two more questions.
THREE_ASK = f"""# The export

:::question
{FORM}

- [ ] A — one file for every note
- [ ] B — one file for each day
- [ ] C — one file for each week

Recommended: A
:::

:::question
{CELL}

- [ ] Yes
- [ ] No

Recommended: Yes
:::

:::question
{DAY}

- [ ] ISO
- [ ] Local

Recommended: ISO
:::
"""
# Two blocks of one prompt.
TWINS_ASK = f"""# The export forms

:::question
{FORM}

- [ ] A — one file for every note
- [ ] B — one file for each day

Recommended: A
:::

:::question
{FORM}

- [ ] B — one file for each day
- [ ] A — one file for every note

Recommended: B
:::
"""
SECOND = "the second one"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.inbox_task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def asked(checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str) -> Ask:
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    return world.ask_of(checkout)


def words(said: str) -> ThreadAnswer:
    """His words in the answer's box, with no pick."""
    return ThreadAnswer(text=said)


def typed(
    checkout: Path, fake: FakePlannotator, question: str, said: str, reply: str
) -> Took:
    return took_typed.took(
        checkout, world.SLUG, Typed(question=question, words=said, reply=reply), fake
    )


def listed(checkout: Path, fake: FakePlannotator) -> list[str]:
    """The ids of the owner's replies that `lem ask show` lists as not handled."""
    return [one.id for one in world.show_asks(checkout, fake).replies]


def test_his_words_with_no_pick_in_the_inbox_record_nothing_and_come_back_as_unread(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, THREE_ASK)
    reply = fake.owner_answers("msg_1", {"msg_1/q-1": words(SECOND)}, "Answered 1.")
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert took.recorded == ()
    (unread,) = took.unread
    assert f"his words {SECOND!r} name no option of it" in unread
    assert f"the question {FORM!r}" in unread
    assert unread.endswith(
        f'lem ask took {world.SLUG} --typed "LABEL" --question {ask.id}/1 --reply {reply}'
    )
    assert f"{ask.id}/1" in took.waiting
    after = world.ask_of(checkout)
    assert after.questions[0].answer is None
    assert reply not in after.handled
    assert fake.states["msg_1/q-1"] == "sent"
    took = typed(checkout, fake, f"{ask.id}/1", "B", reply)
    ((recorded,),) = (took.recorded,)
    assert recorded.answer is not None
    assert (recorded.answer.picked, recorded.answer.source) == (("B",), "typed")


def test_words_on_the_second_of_two_blocks_of_one_prompt_name_the_second_and_the_reply(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, TWINS_ASK)
    reply = fake.owner_answers("msg_1", {"msg_1/q-2": words(SECOND)}, "Answered 1.")
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    (unread,) = took.unread
    assert f"--question {ask.id}/2 --reply {reply}" in unread
    assert f"{ask.id}/1 " not in unread


def from_page(checkout: Path, fake: FakePlannotator, ask: Ask, *answers: str) -> Took:
    end = Annotated(feedback=world.feedback(*answers))
    return took_page.took(
        checkout, world.SLUG, PageEnd(ask=ask.id, page=1, end=end), fake
    )


def test_a_page_records_a_and_keeps_the_question_with_his_words_open_with_its_fault(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, THREE_ASK)
    world.opened(checkout, ask)
    took = from_page(
        checkout,
        fake,
        ask,
        world.answer(1, FORM, "Answer: A"),
        world.answer(2, CELL, "Answer:", f"> {SECOND}"),
    )
    assert [
        (one.question, one.answer.words if one.answer else None)
        for one in took.recorded
    ] == [(f"{ask.id}/1", "A")]
    (unread,) = took.unread
    assert f"the question {CELL!r}: his words {SECOND!r} name no option of it" in unread
    assert unread.endswith(f'--typed "LABEL" --question {ask.id}/2')
    assert took.waiting == (f"{ask.id}/2", f"{ask.id}/3")
    (withdrawal,) = [message for _, message in fake.messages if message.supersedes]
    assert withdrawal.supersedes == ("msg_1/q-1",)
    assert "Taken from the page at the Mac" in withdrawal.body
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["answered", "open", "open"]
    assert after.pages[0].ended == "answered"
    assert fake.states["msg_1/q-2"] == "open"


def test_a_page_with_his_words_and_a_prompt_that_does_not_match_is_still_refused_whole(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, THREE_ASK)
    world.opened(checkout, ask)
    with pytest.raises(Refusal) as caught:
        from_page(
            checkout,
            fake,
            ask,
            world.answer(1, FORM, "Answer:", f"> {SECOND}"),
            world.answer(2, DAY, "Answer: ISO"),
        )
    assert caught.value.code == page_took.UNREAD
    assert f"Q2 answers {DAY!r}, not {CELL!r}" in caught.value.why
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["open", "open", "open"]
    assert after.pages[0].ended == "unread"


def test_a_reply_with_a_pick_and_words_stays_listed_until_the_session_takes_the_words(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, THREE_ASK)
    reply = fake.owner_answers(
        "msg_1",
        {"msg_1/q-1": ThreadAnswer(selected=("A",)), "msg_1/q-2": words("keep it")},
        "Answered 2.",
    )
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert [one.question for one in took.recorded] == [f"{ask.id}/1"]
    assert len(took.unread) == 1
    assert listed(checkout, fake) == [reply]
    typed(checkout, fake, f"{ask.id}/2", "Yes", reply)
    assert reply in world.ask_of(checkout).handled
    assert listed(checkout, fake) == []
    again = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert (again.recorded, again.unread) == ((), ())


def test_a_reply_with_words_for_two_questions_is_handled_only_after_the_second_take(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, THREE_ASK)
    reply = fake.owner_answers(
        "msg_1",
        {"msg_1/q-1": words(SECOND), "msg_1/q-2": words("keep it")},
        "Answered 2.",
    )
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert len(took.unread) == 2
    typed(checkout, fake, f"{ask.id}/1", "B", reply)
    assert listed(checkout, fake) == [reply]
    typed(checkout, fake, f"{ask.id}/2", "Yes", reply)
    assert listed(checkout, fake) == []
    assert world.ask_of(checkout).questions[2].state == "open"
