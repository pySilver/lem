"""The fake of the Plannotator port is a `Plannotator` the type checker takes, keeps what it was
given, answers as the case says, and refuses as the adapter does."""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.kernel.errors import Fault, Refusal
from lem.ports.plannotator import PageFile
from lem.ports.plannotator_cards import NewCard
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_interview import Interview, Question
from lem.ports.plannotator_pages import Approved

if TYPE_CHECKING:
    from lem.ports.plannotator import Plannotator

WHERE = PageFile(folder="/tmp/task/pages", name="criteria")


def test_the_fake_answers_a_page_as_the_case_says() -> None:
    fake = FakePlannotator()
    port: Plannotator = fake
    page = port.annotate(WHERE, "# Criteria\n", tailscale=False)
    assert port.annotated(page, 0) is None
    fake.annotate_ends["criteria"] = Approved()
    assert port.annotated(page, 0) == Approved()
    assert fake.pages == [(page, "# Criteria\n", False)]


def test_the_fake_keeps_the_rules_that_need_no_program() -> None:
    port: Plannotator = FakePlannotator()
    with pytest.raises(Fault):
        port.annotate(WHERE, "Criteria\n", tailscale=False)
    bundle = Interview(title="Which", questions=(Question(id="q1", prompt="Which?"),))
    with pytest.raises(Refusal) as refused:
        port.interview(WHERE, bundle, tailscale=True)
    assert refused.value.code == "plannotator-no-tailnet"


def test_the_fake_threads_messages_by_name_and_keeps_cards() -> None:
    fake = FakePlannotator()
    port: Plannotator = fake
    first = port.send(Message(thread="lem plannotator-port", body="Which one?"))
    second = port.send(
        Message(thread="lem plannotator-port", body="B.", reply_to="msg_1")
    )
    assert (first.new_thread, second.new_thread) == (True, False)
    assert second.thread_id == first.thread_id
    assert [one.body for one in port.thread(first.thread_id).messages] == [
        "Which one?",
        "B.",
    ]
    card = port.create(NewCard(title="Plannotator port"))
    assert port.move(card.id, "done", None).column == "done"


def test_the_fake_refuses_with_no_inbox_and_with_the_board_off() -> None:
    port: Plannotator = FakePlannotator(inbox_runs=False)
    with pytest.raises(Refusal) as refused:
        port.send(Message(thread="lem plannotator-port", body="Which one?"))
    assert refused.value.code == "plannotator-no-inbox"
    port = FakePlannotator(board_on=False)
    with pytest.raises(Refusal) as refused:
        port.create(NewCard(title="Plannotator port"))
    assert refused.value.code == "plannotator-board_off"
