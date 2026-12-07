"""His words for a question that has an answer from elsewhere, and his words when an effect of a
take fails: never dropped with no word (review 1 of ask-answers-never-lost, findings 1 and 2)."""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import took_inbox, took_page
from lem.app.asks.took_out import PageEnd
from lem.kernel.errors import Refusal
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import ThreadAnswer
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Page
    from lem.records.asks import Ask

# Each ask here goes to the task's Inbox thread: its wait is no talk (`world.inbox_task`, or the
# criteria of a request somebody else wrote under "busy"). A page laid on such an ask by hand
# (`world.opened`) is a record that only Lem 0.4.23 wrote, since `lem ask page` refuses an ask of
# the Inbox now: the cases that open one hold that record on purpose (criterion 8 of
# `docs/plans/2026-12-05-one-question-one-place.md`).

FORM = "Which export form?"
CELL = "Keep the empty cell?"
ASK = f"""# The export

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
"""
WEEKLY = "a file per week"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.inbox_task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def asked(checkout: Path, fake: FakePlannotator, tmp_path: Path) -> Ask:
    """The ask, sent to the Inbox and open on a page at the Mac: a record of Lem 0.4.23."""
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", ASK))
    ask = world.ask_of(checkout)
    world.opened(checkout, ask)
    return ask


def from_page_with_no_inbox(
    checkout: Path, fake: FakePlannotator, ask: Ask, *answers: str
) -> Refusal:
    """The page's answers taken while the Inbox stops, so the withdrawal they owe stays due:
    the refusal."""
    fake.inbox_runs = False
    end = Annotated(feedback=world.feedback(*answers))
    with pytest.raises(Refusal) as refused:
        took_page.took(checkout, world.SLUG, PageEnd(ask=ask.id, page=1, end=end), fake)
    fake.inbox_runs = True
    return refused.value


def test_his_words_in_a_later_reply_for_a_question_answered_on_a_page_come_back_as_unread(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    refused = from_page_with_no_inbox(
        checkout, fake, ask, world.answer(1, FORM, "Answer: A")
    )
    assert refused.code == "ask-effect-due"
    assert world.ask_of(checkout).questions[0].state == "answered"
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(other=WEEKLY)}, "Answered 1."
    )
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert took.recorded == ()
    (unread,) = took.unread
    assert (
        f"the question {FORM!r}, answered before with 'A' from the page at the Mac: his own "
        "words"
    ) in unread
    assert repr(WEEKLY) in unread
    assert f"--question {ask.id}/1 --reply {reply}" in unread
    assert reply not in world.ask_of(checkout).handled


def test_an_effect_that_fails_after_a_page_says_his_words_it_could_not_read(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    refused = from_page_with_no_inbox(
        checkout,
        fake,
        ask,
        world.answer(1, FORM, "Answer: A"),
        world.answer(2, CELL, "Answer:", "> keep it"),
    )
    assert refused.code == "ask-effect-due"
    assert f"the answers are on record ({FORM} A)" in refused.why
    assert "his words 'keep it' name no option of it" in refused.why
    assert f'--typed "LABEL" --question {ask.id}/2' in refused.why


def from_inbox_with_a_page_that_does_not_stop(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    body: str,
) -> Refusal:
    """His pick of B for the first question, in a reply whose text is `body`, taken while the
    page of the ask at the Mac still runs and does not stop: the refusal."""
    asked(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("B",))}, body
    )

    def fails(page: Page) -> None:
        raise Refusal("plannotator-stop", "the page did not stop", "lem doctor")

    monkeypatch.setattr(fake, "stop", fails)
    with pytest.raises(Refusal) as refused:
        took_inbox.took(checkout, world.SLUG, reply, fake)
    assert world.ask_of(checkout).handled == (reply,)
    return refused.value


def test_an_effect_that_fails_after_an_inbox_take_names_his_own_words_of_the_reply(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    refused = from_inbox_with_a_page_that_does_not_stop(
        checkout,
        fake,
        tmp_path,
        monkeypatch,
        "Answered 1 question.\n\nShip it before Friday",
    )
    assert refused.code == "ask-effect-due"
    assert f"the answers are on record ({FORM} B)" in refused.why
    assert (
        "the owner's own words, which the take gives as its notes: 'Ship it before Friday' "
        "from the reply msg_"
    ) in refused.why


def test_an_effect_that_fails_after_an_inbox_take_of_his_picks_alone_says_no_words(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    refused = from_inbox_with_a_page_that_does_not_stop(
        checkout, fake, tmp_path, monkeypatch, "Answered 1 question."
    )
    ask = world.ask_of(checkout)
    assert refused.why == (
        f"the answers are on record ({FORM} B), and an effect they owe did not run and "
        f"stays due: {ask.id}: stop: the page did not stop"
    )
