"""His word typed in the session closes the criteria's page of a talk (criterion 2 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 2): his yes as `lem criteria approve
--file` (`app/criteria/typed_yes.py`) and his note as `lem criteria change --typed` with no
`--question` answer the criteria's ask from `typed` and close its page, whose record ends
`stopped` while `lem ask page` reports `answered`."""

from functools import partial
from typing import TYPE_CHECKING

import pytest

from lem.app.criteria import approve, typed, typed_yes
from lem.model.criteria import answered
from lem.ports.plannotator_pages import Dismissed
from unit.asks import pages, world
from unit.asks.talk_pages import criteria_asked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from unit.asks.pages import Pages, Tree

ANSWERED = "The owner answered in the terminal (or the Inbox), and Lem closed the page."


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> Pages:
    """The page's program, which ends as closed by the owner once its rounds ran out: a page
    that no stop of Lem's ends reads as `dismissed`, and never runs on."""
    found = pages.pages()
    found.annotate_ends["page"] = Dismissed()
    return found


@pytest.fixture
def tree() -> Tree:
    return pages.tree()


@pytest.fixture
def mac(fake: Pages, tree: Tree, tmp_path: Path) -> Mac:
    return pages.mac_of(fake, tree, tmp_path)


@pytest.mark.parametrize("said", ["yes", "no"])
def test_criterion_2_his_typed_word_with_no_question_closes_the_criteria_page(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, said: str
) -> None:
    path = criteria_asked(checkout, fake)
    ask = world.ask_of(checkout)
    assert ask.criteria is not None
    asked = approve.Asked(by="owner", path=path)
    fake.rounds = 5
    tree.then = (
        partial(typed_yes.approved, checkout, world.SLUG, asked, fake)
        if said == "yes"
        else partial(typed.typed, checkout, world.SLUG, "why two columns?", fake)
    )
    paged = pages.shown(checkout, ask.id, mac)
    assert (paged.ended, paged.took, paged.say) == ("answered", None, ANSWERED)
    after = world.read(checkout)
    (question,) = after.task.asks[0].questions
    assert (question.state, question.answer) == ("answered", None)
    assert after.task.asks[0].pages[0].ended == "stopped"
    found = answered.on_record(after.task, ask.criteria.question)
    assert found is not None
    assert found.answer is not None
    assert (found.answer.option, found.answer.came) == (said, "typed")
