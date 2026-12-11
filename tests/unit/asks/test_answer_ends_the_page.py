"""His answer ends a talk's page in the Inbox (task 3 of
`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`): criterion 4, his Inbox reply to one
question of two records it and leaves the page over the session while the other waits; criterion
5, his words typed in the session do the same and withdraw the question they answered in the
Inbox. The answer to the last question writes the page's end and its stop, and that stop sends
no signal to the page's pid, which is the page's own `lem ask page`. A talk's page as Lem 0.4.27
put it, in the session, still stops at the first answer, and its stop still stops its program.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import due, took_inbox, took_typed
from lem.app.asks.took_out import Typed
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.ask_steps import Due
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask

QUEUED = ThreadAnswer(selected=("A",))
KEEP = ThreadAnswer(selected=("Yes",))


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    """The owner's Inbox on this Mac, which runs."""
    return FakePlannotator(session=world.SESSION)


def shown_page(checkout: Path, fake: FakePlannotator) -> Ask:
    """A talk's page of two questions in the task's Inbox thread, written as its record, sent,
    and shown over the session as `lem ask page` records it: the ask as the record holds it
    now."""
    path = world.ask_file(checkout.parent / "session", world.TWO_ASK)
    ask = world.inbox_page(checkout, fake, path)
    assert (ask.place, len(ask.questions)) == ("inbox", 2)
    assert ask.receipt is not None
    world.opened(checkout, ask)
    return world.ask_of(checkout)


def names_of(ask: Ask) -> tuple[str, str]:
    """The Inbox's name `MESSAGE/KEY` of each of the ask's two questions."""
    message = ask.receipt.message_id if ask.receipt else ""
    first, second = (f"{message}/{one.key}" for one in ask.questions)
    return first, second


def replied(fake: FakePlannotator, ask: Ask, name: str, answer: ThreadAnswer) -> str:
    """His reply in the ask's thread that sends `answer` to the question `name`: its id."""
    thread = ask.receipt.thread_id if ask.receipt else ""
    return fake.owner_answers(thread, {name: answer}, "")


def typed(checkout: Path, fake: FakePlannotator, question: str, words: str) -> None:
    """His words typed in the session as the answer to `question` (`ASK/N`)."""
    given = Typed(question=question, words=words)
    took_typed.took(checkout, world.SLUG, given, fake)


def assert_waits(ask: Ask) -> None:
    """The first question answered, the second open, and the page over the session still runs
    with no stop owed."""
    assert [one.state for one in ask.questions] == ["answered", "open"]
    assert [page.ended for page in ask.pages] == [None]
    assert ask.due == ()


def assert_ended(ask: Ask, fake: FakePlannotator) -> None:
    """Both questions answered, the page's end on record, its stop run, and no signal sent to
    its pid."""
    assert [one.state for one in ask.questions] == ["answered", "answered"]
    assert [page.ended for page in ask.pages] == ["stopped"]
    assert ask.due == ()
    assert fake.stopped == []


def test_criterion_4_his_inbox_reply_ends_the_page_only_when_no_question_waits(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = shown_page(checkout, fake)
    first, second = names_of(ask)
    reply = replied(fake, ask, first, QUEUED)
    took_inbox.took(checkout, world.SLUG, reply, fake)
    now = world.ask_of(checkout)
    assert_waits(now)
    answer = now.questions[0].answer
    assert answer is not None
    assert (answer.source, answer.words) == ("inbox", "A")
    reply = replied(fake, ask, second, KEEP)
    took_inbox.took(checkout, world.SLUG, reply, fake)
    after = world.ask_of(checkout)
    assert_ended(after, fake)
    assert [one.answer.source for one in after.questions if one.answer] == [
        "inbox",
        "inbox",
    ]


def test_criterion_5_his_typed_answer_withdraws_its_question_and_ends_the_page_last(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = shown_page(checkout, fake)
    first, second = names_of(ask)
    typed(checkout, fake, f"{ask.id}/1", "A")
    assert_waits(world.ask_of(checkout))
    assert (fake.states[first], fake.states[second]) == ("superseded", "open")
    typed(checkout, fake, f"{ask.id}/2", "Yes")
    assert_ended(world.ask_of(checkout), fake)
    assert fake.states[second] == "superseded"


def test_criterion_4_the_stop_of_a_talks_page_in_the_inbox_sends_no_signal(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = shown_page(checkout, fake)
    stop = Due(effect="stop", page=ask.pages[0].number, since=world.EARLY)
    due.run(fake, world.folder_of(checkout), ask, stop)
    assert fake.stopped == []


def test_a_talks_page_of_0427_in_the_session_still_stops_at_the_first_answer(
    checkout: Path, fake: FakePlannotator
) -> None:
    path = world.ask_file(checkout.parent / "session", world.TWO_ASK)
    ask = world.session_page(checkout, path)
    page = world.opened(checkout, ask)
    typed(checkout, fake, f"{ask.id}/1", "A")
    now = world.ask_of(checkout)
    assert [one.state for one in now.questions] == ["answered", "open"]
    assert [one.ended for one in now.pages] == ["stopped"]
    assert [one.pid for one in fake.stopped] == [page.pid]
