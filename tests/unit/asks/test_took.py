"""`lem ask took` and `lem ask close`: the owner's answer, from a page, the Inbox or the terminal,
closes in the other places exactly the questions it answers, and a second answer changes nothing
(criteria 4 and 9 of `docs/plans/2026-12-04-questions-on-plannotator.md`)."""

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import close, page_took, show, took_inbox, took_page, took_typed
from lem.app.asks import inbox as inboxes
from lem.app.asks.took_out import PageEnd, Typed
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.ports.plannotator_pages import Annotated, Dismissed
from lem.ports.plannotator_threads import ThreadAnswer
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent
    from lem.records.asks import Ask

# Each ask here goes to the task's Inbox thread: its wait is no talk (`world.inbox_task`, or the
# criteria of a request somebody else wrote under "busy"). A page laid on such an ask by hand
# (`world.opened`) is a record that only Lem 0.4.23 wrote, since `lem ask page` refuses an ask of
# the Inbox now: the cases that open one hold that record on purpose (criterion 8 of
# `docs/plans/2026-12-05-one-question-one-place.md`).

FORM = "Which export form, A or B?"
CELL = "Keep the empty cell? (y/n)"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.inbox_task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def asked(checkout: Path, fake: FakePlannotator, tmp_path: Path) -> Ask:
    """Criterion 4, step 1: the two questions are open on a page and in the Inbox, a record
    of Lem 0.4.23."""
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", world.TWO_ASK))
    ask = world.ask_of(checkout)
    world.opened(checkout, ask)
    return world.ask_of(checkout)


def from_page(
    checkout: Path, fake: FakePlannotator, ask: Ask, *answers: str
) -> took_page.Took:
    end = Annotated(feedback=world.feedback(*answers))
    return took_page.took(
        checkout, world.SLUG, PageEnd(ask=ask.id, page=1, end=end), fake
    )


def states(fake: FakePlannotator) -> dict[str, str]:
    return dict(fake.states)


def withdrawals(fake: FakePlannotator) -> list[Message]:
    return [message for _, message in fake.messages if message.supersedes]


def test_a_pick_on_the_page_withdraws_that_question_in_the_inbox_and_the_other_stays_open(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    took = from_page(
        checkout, fake, ask, world.answer(1, FORM, "Answer: A (your recommendation)")
    )
    assert [
        (one.question, one.answer.words, one.answer.source)
        for one in took.recorded
        if one.answer
    ] == [(f"{ask.id}/1", "A", "page")]
    assert took.waiting == (f"{ask.id}/2",)
    (withdrawal,) = withdrawals(fake)
    assert withdrawal.supersedes == ("msg_1/q-1",)
    assert withdrawal.reply_to == "msg_1"
    assert "Taken from the page at the Mac" in withdrawal.body
    assert states(fake) == {"msg_1/q-1": "superseded", "msg_1/q-2": "open"}
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["answered", "open"]
    assert after.questions[0].answer is not None
    assert (after.questions[0].answer.page, after.pages[0].ended) == (1, "answered")
    assert after.due == ()
    assert fake.stopped == []


def test_his_reply_b_in_the_inbox_an_hour_later_records_nothing_and_says_a_came_from_the_page(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    from_page(checkout, fake, ask, world.answer(1, FORM, "Answer: A"))
    reply = fake.owner_reply("msg_1", "B")
    took = took_typed.took(
        checkout,
        world.SLUG,
        Typed(question=f"{ask.id}/1", words="B", reply=reply),
        fake,
    )
    assert took.recorded == ()
    ((before,),) = (took.before,)
    assert before.answer is not None
    assert (before.question, before.answer.words, before.answer.source) == (
        f"{ask.id}/1",
        "A",
        "page",
    )
    assert world.ask_of(checkout).questions[0].answer == before.answer
    assert len(withdrawals(fake)) == 1


def test_a_pick_in_the_inbox_sent_after_the_page_records_nothing_and_says_the_first(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.owner_picks("msg_1/q-1", ThreadAnswer(selected=("B",)))
    from_page(checkout, fake, ask, world.answer(1, FORM, "Answer: A"))
    fake.states["msg_1/q-1"] = "picked"
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("B",))}, "Answered 1 question."
    )
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert took.recorded == ()
    assert [
        (one.question, one.answer.words if one.answer else None) for one in took.before
    ] == [(f"{ask.id}/1", "A")]


def test_answered_in_the_inbox_first_the_page_stops_and_no_withdrawal_is_sent(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("A",))}, "Answered 1 question."
    )
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert [
        (one.question, one.answer.source if one.answer else None)
        for one in took.recorded
    ] == [(f"{ask.id}/1", "inbox")]
    after = world.ask_of(checkout)
    assert after.questions[0].answer is not None
    assert after.questions[0].answer.reply == reply
    assert after.handled == (reply,)
    assert withdrawals(fake) == []
    assert [page.pid for page in fake.stopped] == [world.PAGE_PID + 1]
    assert after.pages[0].ended == "stopped"
    assert states(fake)["msg_1/q-2"] == "open"


def test_answers_in_two_inbox_replies_say_what_waits_and_the_first_is_not_given_again(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    first = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("A",))}, "Answered 1 question."
    )
    took = took_inbox.took(checkout, world.SLUG, first, fake)
    assert took.waiting == (f"{ask.id}/2",)
    second = fake.owner_answers(
        "msg_1", {"msg_1/q-2": ThreadAnswer(selected=("Yes",))}, "Answered 1 question."
    )
    took = took_inbox.took(checkout, world.SLUG, second, fake)
    assert [one.question for one in took.recorded] == [f"{ask.id}/2"]
    assert took.before == ()
    assert took.waiting == ()


def test_typed_in_the_terminal_first_the_page_stops_and_the_inbox_question_is_withdrawn(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    took = took_typed.took(
        checkout,
        world.SLUG,
        Typed(question=f"{ask.id}/2", words="yes", reply=None),
        fake,
    )
    ((recorded,),) = (took.recorded,)
    assert recorded.answer is not None
    assert (recorded.answer.words, recorded.answer.picked, recorded.answer.source) == (
        "Yes",
        ("Yes",),
        "typed",
    )
    assert [message.supersedes for message in withdrawals(fake)] == [("msg_1/q-2",)]
    assert [page.pid for page in fake.stopped] == [world.PAGE_PID + 1]
    assert states(fake) == {"msg_1/q-1": "open", "msg_1/q-2": "superseded"}


def test_a_late_end_of_the_first_page_reads_by_its_own_list_after_a_page_of_the_rest(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    from_page(checkout, fake, ask, world.answer(1, FORM, "Answer: A"))
    world.opened(checkout, world.ask_of(checkout), keys=("2",), number=2)
    end = Annotated(feedback=world.feedback(world.answer(1, CELL, "Answer: No")))
    took = took_page.took(
        checkout, world.SLUG, PageEnd(ask=ask.id, page=2, end=end), fake
    )
    assert [
        (one.question, one.answer.words if one.answer else None)
        for one in took.recorded
    ] == [(f"{ask.id}/2", "No")]
    assert took.waiting == ()


@pytest.mark.parametrize(
    ("text", "said"),
    [
        pytest.param(
            "# Annotation Feedback\n\nlooks fine\n---\n",
            'the page\'s output has no part "Answers to your questions"',
            id="no-part-of-answers",
        ),
        pytest.param(
            world.feedback(world.answer(1, FORM, "Answer: C")),
            "'C' is no option of it",
            id="an-option-it-does-not-have",
        ),
        pytest.param(
            world.feedback(world.answer(1, CELL, "Answer: Yes")),
            f"Q1 answers {CELL!r}, not {FORM!r}",
            id="not-that-pages-question",
        ),
    ],
)
def test_a_page_lem_cannot_read_is_refused_records_nothing_and_every_question_waits(
    checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str, said: str
) -> None:
    ask = asked(checkout, fake, tmp_path)
    with pytest.raises(Refusal) as caught:
        took_page.took(
            checkout,
            world.SLUG,
            PageEnd(ask=ask.id, page=1, end=Annotated(feedback=text)),
            fake,
        )
    assert caught.value.code == page_took.UNREAD
    assert said in caught.value.why
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["open", "open"]
    assert after.pages[0].ended == "unread"
    assert withdrawals(fake) == []
    assert states(fake) == {"msg_1/q-1": "open", "msg_1/q-2": "open"}


def test_a_page_closed_with_no_answer_records_nothing_and_marks_the_ask_dismissed(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    took = took_page.took(
        checkout, world.SLUG, PageEnd(ask=ask.id, page=1, end=Dismissed()), fake
    )
    assert (took.recorded, took.waiting) == ((), (f"{ask.id}/1", f"{ask.id}/2"))
    after = world.ask_of(checkout)
    assert (after.pages[0].ended, after.dismissed is not None) == ("dismissed", True)
    assert withdrawals(fake) == []


@dataclass
class Stopping(FakePlannotator):
    """An Inbox that stops after the answer is written: its sends fail while `down`."""

    down: bool = False

    def send(self, message: Message) -> Sent:
        if self.down:
            raise Refusal(
                "plannotator-no-inbox",
                "the Plannotator Inbox does not run",
                "lem doctor",
            )
        return super().send(message)


def test_an_inbox_stopped_after_the_write_keeps_the_answer_and_the_withdrawal_due_for_the_next_took(
    checkout: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake = Stopping(session=world.SESSION)
    ask = asked(checkout, fake, tmp_path)
    fake.down = True
    monkeypatch.setattr(inboxes, "bound", lambda folder, environ: fake)
    argv = [
        "--repo",
        str(checkout),
        "ask",
        "took",
        world.SLUG,
        "--typed",
        "A",
        "--question",
        f"{ask.id}/1",
    ]
    code = lazy.main(argv)
    refusal = json.loads(capsys.readouterr().out)["refusal"]
    assert (code, refusal["code"]) == (1, "ask-effect-due")
    assert "the answers are on record (Which export form, A or B? A)" in refusal["why"]
    after = world.ask_of(checkout)
    assert after.questions[0].state == "answered"
    (due,) = [one for one in after.due if one.effect == "withdraw"]
    assert due.idempotency_key == f"{ask.idempotency_key}-answered-1"
    fake.down = False
    again = took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="B", reply=None), fake
    )
    assert again.recorded == ()
    (withdrawal,) = withdrawals(fake)
    assert withdrawal.idempotency_key == due.idempotency_key
    assert [one.effect for one in world.ask_of(checkout).due] == []
    assert states(fake)["msg_1/q-1"] == "superseded"


def test_lem_ask_show_runs_a_withdrawal_still_due_with_the_same_key(
    checkout: Path, tmp_path: Path
) -> None:
    fake = Stopping(session=world.SESSION)
    ask = asked(checkout, fake, tmp_path)
    fake.down = True
    with pytest.raises(Refusal):
        took_typed.took(
            checkout,
            world.SLUG,
            Typed(question=f"{ask.id}/1", words="A", reply=None),
            fake,
        )
    fake.down = False
    shown = show.show(checkout, world.SLUG, fake, world.SESSION)
    assert shown.due == ()
    (withdrawal,) = withdrawals(fake)
    assert withdrawal.idempotency_key == f"{ask.idempotency_key}-answered-1"
    (listed,) = shown.asks
    assert listed.open == (f"{ask.id}/2",)


def test_close_withdraws_each_open_question_in_one_message_and_stops_the_page(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    closed = close.close(checkout, world.SLUG, (ask.id, "the task was dropped"), fake)
    assert closed.withdrawn == (f"{ask.id}/1", f"{ask.id}/2")
    (withdrawal,) = withdrawals(fake)
    assert withdrawal.supersedes == ("msg_1/q-1", "msg_1/q-2")
    assert withdrawal.body == "No longer asked: the task was dropped"
    assert [page.pid for page in fake.stopped] == [world.PAGE_PID + 1]
    assert [one.state for one in world.ask_of(checkout).questions] == [
        "withdrawn",
        "withdrawn",
    ]


def test_typed_words_for_the_criteria_are_refused_with_the_commands_that_take_them(
    checkout: Path, fake: FakePlannotator
) -> None:
    with pytest.raises(Refusal) as caught:
        took_typed.took(
            checkout,
            world.SLUG,
            Typed(question="q9-none/1", words="yes", reply=None),
            fake,
        )
    assert caught.value.code == "no-ask"
