"""A talk's page goes to the task's Inbox thread when it is put (task 1 of
`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`): criterion 1, the ask is sent as one
message to the task's thread, marked as a talk's page, with the thread's link in the put's line
and the Inbox's link to its explainer; criterion 6, a line and the criteria of a talk stay in
the session; criterion 7, the put says none of the page's questions and opens no page; criterion
9, with the Inbox off nothing is sent or written, and the refusal says how the owner starts it.
"""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_ask, criteria_put, explained, put
from lem.cli.doctor import plannotator_words
from lem.kernel.errors import Refusal
from lem.model.asks import place
from lem.model.task.explainer_address import Bases
from lem.records.approvals import Approval
from lem.records.asks import Ask, Sender
from lem.records.criteria import Criteria
from lem.records.holds import OwnerHold
from unit.asks import world
from unit.criteria.world import FULL, SMALL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Kind

BASES = Bases(
    local="http://127.0.0.1:4537",
    tailnet="http://macbook.tail1234.ts.net:4537",
    host="macbook",
    workspace="shop",
)
PAGES = f"macbook/shop/tasks/{world.SLUG}/explainer"
# His order on a task past his yes: a talk, whose page holds no part of a page past his yes.
ORDER = OwnerHold(on="order", line="the owner's order waits", since=world.EARLY)
YES = Approval(
    number=1,
    at=world.EARLY,
    by="owner",
    size="full",
    why="his yes",
    digest="d",
    criteria=(),
)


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


def put_page(
    checkout: Path,
    fake: FakePlannotator,
    text: str = world.TWO_ASK,
    named: explained.Named | None = None,
) -> put.Put:
    """`lem ask put` of the page `text` in the task's session."""
    path = world.ask_file(checkout.parent / "session", text)
    return world.put_ask(checkout, fake, path, named=named)


def stored_text(checkout: Path, ask: Ask) -> str:
    """The ask's stored question."""
    return (world.folder_of(checkout) / ask.path).read_text(encoding="utf-8")


# ---- criterion 1: the interview's page goes to the task's thread, sent as the session ----


def test_criterion_1_a_talks_page_is_sent_to_the_tasks_thread_as_one_message(
    checkout: Path, fake: FakePlannotator
) -> None:
    said = put_page(checkout, fake)
    ask = world.ask_of(checkout)
    assert (ask.kind, ask.place) == ("page", "inbox")
    ((sent, message),) = fake.messages
    assert message.thread == world.SLUG
    assert len(sent.questions) == 2
    assert ask.at_mac is True
    assert ask.receipt is not None
    assert ask.receipt.sender == Sender(by="session", claude=world.SESSION)
    assert [one.key for one in ask.questions] == ["q-1", "q-2"]
    assert said.thread == ask.receipt.url
    assert ask.receipt.url in said.say


def test_criterion_1_a_talks_page_attaches_and_links_its_explainer_on_the_tailnet(
    checkout: Path, fake: FakePlannotator
) -> None:
    """Question 10 of the plan talk: the stored link and the place read one rule."""
    name = world.explainer(checkout, kind="interview").name
    put_page(checkout, fake, named=explained.Named(name=name, bases=BASES))
    ask = world.ask_of(checkout)
    page = world.folder_of(checkout) / "explainer" / f"{name}"
    line = f"Explainer: [{name}]({BASES.tailnet}/{PAGES}/{name}) `{page}`"
    assert stored_text(checkout, ask).split("\n")[2] == line
    ((_, message),) = fake.messages
    assert line in message.body
    assert message.attachments == (str(page),)


def test_criterion_1_a_talks_page_past_his_yes_needs_no_part_of_a_page_past_his_yes(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    past = Criteria(approvals=(YES,))
    world.task(checkout, status="building", hold=ORDER, criteria=past)
    put_page(checkout, fake)
    assert world.ask_of(checkout).at_mac is True
    # The same page on a wait that is no talk's is refused for the parts it lacks.
    other = world.workspace(tmp_path / "other")
    world.task(other, status="building", hold=world.FACT, criteria=past)
    with pytest.raises(Refusal) as refused:
        put_page(other, fake)
    assert refused.value.code == "ask-markdown"
    assert "Agreed" in refused.value.why


def test_criterion_1_the_place_reads_the_asks_kind_beside_the_talk() -> None:
    cases: list[tuple[bool, Kind, str]] = [
        (True, "page", "inbox"),
        (True, "line", "session"),
        (False, "page", "inbox"),
        (False, "line", "inbox"),
    ]
    for talk, kind, where in cases:
        assert place.ask_place_of(talk=talk, kind=kind) == where


def test_criterion_1_at_mac_is_left_out_of_an_ask_that_is_no_talks_page() -> None:
    old = msgspec.json.decode(msgspec.json.encode(world.OLD_ASK), type=Ask)
    assert old.at_mac is False
    assert "at_mac" not in json.loads(msgspec.json.encode(old))
    marked = msgspec.structs.replace(old, at_mac=True)
    assert json.loads(msgspec.json.encode(marked))["at_mac"] is True


# ---- criterion 6: a line and the criteria of a talk stay in the session ----


def test_criterion_6_a_line_of_a_talk_stays_in_the_session(checkout: Path) -> None:
    stopped = FakePlannotator(session=world.SESSION, inbox_runs=False)
    path = world.ask_file(checkout.parent / "session", world.LINE_ASK)
    said = world.put_ask(checkout, stopped, path)
    ask = world.ask_of(checkout)
    assert (ask.kind, ask.place, ask.at_mac, ask.receipt) == (
        "line",
        "session",
        False,
        None,
    )
    assert said.say == "Keep the empty cell for a missing note?"
    assert stopped.messages == []


@pytest.mark.parametrize(("text", "kind"), [(FULL, "page"), (SMALL, "line")])
def test_criterion_6_the_criteria_of_a_talk_stay_in_the_session(
    tmp_path: Path, text: str, kind: str
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, text)
    stopped = FakePlannotator(session=world.SESSION, inbox_runs=False)
    named = world.criteria_named(checkout)
    given = criteria_ask.Given(explainer=explained.Named(name=named.name, bases=BASES))
    said = criteria_put.put(checkout, world.SLUG, world.SESSION, stopped, given)
    ask = world.ask_of(checkout)
    assert (ask.kind, ask.place, ask.at_mac, ask.receipt) == (
        kind,
        "session",
        False,
        None,
    )
    assert stopped.messages == []
    # The session says one place: the criteria's page over the session, or the line's question.
    page = f"A page over the session: lem ask page {world.SLUG} {ask.id}"
    shown = page if kind == "page" else ask.questions[0].prompt
    assert said.say == shown
    if named.name is not None:
        link = f"{BASES.local}/{PAGES}/{named.name}"
        assert f"({link})" in stored_text(checkout, ask)


# ---- criterion 7: one place, and the put's line names none of the questions ----


def test_criterion_7_the_put_says_the_threads_link_and_the_page_command_alone(
    checkout: Path, fake: FakePlannotator
) -> None:
    said = put_page(checkout, fake, world.INTERVIEW_ASK)
    ask = world.ask_of(checkout)
    assert said.say == (
        f"The questions wait in the task's Inbox thread ({said.thread}); show it over "
        f"the session: lem ask page {world.SLUG} {ask.id}"
    )
    assert ask.receipt is not None
    assert said.thread == ask.receipt.url
    assert "\n" not in said.say
    for question in ask.questions:
        assert question.prompt not in said.say
    assert fake.pages == []
    assert len(fake.messages) == 1


# ---- criterion 9: with the Inbox off nothing goes out, and he reads how to start it ----


def test_criterion_9_with_the_inbox_off_a_talks_page_is_refused_with_how_to_start_it(
    checkout: Path,
) -> None:
    stopped = FakePlannotator(session=world.SESSION, inbox_runs=False)
    with pytest.raises(Refusal) as refused:
        put_page(checkout, stopped)
    assert refused.value.code == "plannotator-no-inbox"
    assert "the Plannotator Inbox is off" in refused.value.why
    assert f"`{plannotator_words.START}`" in refused.value.fix
    doctor = plannotator_words.INBOX.without_it
    assert doctor is not None
    assert "which opens its window and turns it on" in doctor
    assert "which opens its window and turns it on" in refused.value.fix
    assert "\n" not in refused.value.why + refused.value.fix
    assert world.read(checkout).task.asks == ()
    assert not any((world.folder_of(checkout) / "ask").glob("*"))
    assert stopped.messages == []
