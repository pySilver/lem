"""A talk's page goes to the task's Inbox thread when it is put (task 1 of
`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`): criterion 1, a talk's page takes
its place in the Inbox, and only a talk's page is marked as one; criterion 6, a line and the
criteria of a talk stay in the session; criterion 7, the put sends one message, says the
thread's link and none of the page's questions, and opens no page.
"""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_ask, criteria_put, explained, put
from lem.model.asks import place
from lem.model.task.explainer_address import Bases
from lem.records.asks import Ask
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


# ---- criterion 1: a talk's page goes to the Inbox, and only a talk's page is marked as one ----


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
