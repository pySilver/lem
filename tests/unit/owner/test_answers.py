"""His answer to a card of a task's session, which `lem ask` puts on the record: the first answer
counts, an answer to a page that changed, to a card that no longer waits or to a question that is
no card is refused (`main`: `answers.py`, `test_board_answers`)."""

from datetime import timedelta

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.kernel.errors import Refusal
from lem.model.owner import answers
from lem.records.holds import OwnerHold, Parked, ReleaseHold
from lem.records.questions import Answer, Question

CARD = Question(
    id="card:p1",
    topic="card",
    question="Keep the empty cell?",
    options=("answered", "closed", "dismissed"),
    digest="d1",
    asked=MOMENT,
)
TAKEN = Answer(option="answered", label="Keep", source="session", at=MOMENT)


def test_the_first_answer_counts() -> None:
    task = record(status="building", questions=(CARD,)).task
    answered = answers.answer(task, CARD.id, "d1", TAKEN)
    assert answered.questions[-1].answer == TAKEN
    with pytest.raises(Refusal) as caught:
        answers.answer(answered, CARD.id, "d1", replace(TAKEN, option="dismissed"))
    assert "the first answer counts" in caught.value.why


def test_an_invalid_option_leaves_the_card_open() -> None:
    task = record(status="building", questions=(CARD,)).task
    with pytest.raises(Refusal) as caught:
        answers.answer(task, CARD.id, "d1", replace(TAKEN, option="later"))
    assert caught.value.code == "option"
    assert "answered, closed, dismissed" in caught.value.fix
    assert task.questions[0].answer is None


@pytest.mark.parametrize(
    ("status", "hold"),
    [
        ("building", Parked(since=MOMENT, words="later")),
        (
            "building",
            ReleaseHold(began="0.4.5", running="0.4.6", say="s", since=MOMENT),
        ),
        ("dropped", None),
    ],
    ids=("parked", "release", "dropped"),
)
def test_a_card_that_no_longer_waits_takes_no_answer_but_its_sessions_end(
    status: str, hold: Parked | ReleaseHold | None
) -> None:
    task = record(status=status, hold=hold, questions=(CARD,)).task
    with pytest.raises(Refusal) as caught:
        answers.answer(task, CARD.id, "d1", TAKEN)
    assert caught.value.code == "question"
    if status != "dropped":
        ended = answers.answer(task, CARD.id, "d1", replace(TAKEN, option="closed"))
        assert ended.questions[0].answer is not None


def test_a_question_of_a_hold_is_no_card_and_takes_no_answer_here() -> None:
    """The questions of a hold (the criteria, a breaker, a plan) are answered in the task's
    session in his own words; the board took answers to them only in Lem 0.4.6."""
    plan = replace(CARD, id="plan:fix-the-login:20261125T100000Z", topic="plan")
    hold = OwnerHold(on="plan", line="read the plan", since=MOMENT)
    task = record(status="planned", hold=hold, questions=(plan,)).task
    with pytest.raises(Refusal) as caught:
        answers.answer(task, plan.id, "d1", replace(TAKEN, option="answered"))
    assert caught.value.code == "question"
    assert caught.value.why == f"{plan.id} no longer waits for the owner"


def test_two_open_cards_can_each_take_an_answer() -> None:
    first = replace(CARD, id="card:p1")
    second = replace(CARD, id="card:p2", asked=MOMENT + timedelta(minutes=1))
    task = record(status="building", questions=(first, second)).task
    answered = answers.answer(task, first.id, first.digest, TAKEN)
    assert answered.questions == (replace(first, answer=TAKEN), second)
    both = answers.answer(answered, second.id, second.digest, TAKEN)
    assert both.questions == (
        replace(first, answer=TAKEN),
        replace(second, answer=TAKEN),
    )


def test_an_answer_to_a_page_that_changed_is_refused() -> None:
    task = record(status="building", questions=(CARD,)).task
    with pytest.raises(Refusal) as caught:
        answers.answer(task, CARD.id, "d2", TAKEN)
    assert "changed after the owner saw it" in caught.value.why


def test_an_answer_to_no_question_of_the_task_is_refused() -> None:
    with pytest.raises(Refusal) as caught:
        answers.answer(record().task, "card:p9", None, TAKEN)
    assert caught.value.code == "question"
