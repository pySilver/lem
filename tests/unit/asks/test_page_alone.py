""" "go alone" or "busy" over an open page of a talk (criterion 6 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 2): the page ends, each question takes its
recommended option as a decision of Lem's, the criteria's page is withdrawn for the approval
without him, which logs a decision of Lem's in the same write (`model/criteria/alone_decision.py`),
and under "busy" the page of criteria somebody else wrote stays open. The page's program and
agterm's tree are the fakes of `pages.py`: an act of the case runs at the tree's first look, while
the page runs."""

from typing import TYPE_CHECKING

import pytest

from lem.app.criteria import approve
from lem.model.criteria import alone_decision, waits
from lem.ports.plannotator_pages import Dismissed
from lem.records.task import Shape
from unit.asks import pages, world
from unit.asks.talk_pages import (
    criteria_asked,
    lems,
    put,
    read_by_the_personas,
    worded,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from lem.model.task.alone_word import Said
    from unit.asks.pages import Pages, Tree

# What the session says: the picks are decisions of Lem's, and the criteria's page takes none.
WENT = f"The task goes alone, and Lem took the picks: lem decisions list {world.SLUG}."
WENT_CRITERIA = (
    "The task goes alone, and the criteria go to the approval without the owner, "
    f"which lem decisions list {world.SLUG} shows once it is made."
)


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


@pytest.mark.parametrize("said", ["busy", "alone"])
def test_criterion_6_busy_or_go_alone_closes_the_open_page_and_takes_its_two_picks(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path, said: Said
) -> None:
    world.task(checkout)
    ask = put(checkout, fake, tmp_path)
    fake.rounds = 5
    tree.then = worded(checkout, fake, said)
    paged = pages.shown(checkout, ask.id, mac)
    assert (paged.ended, paged.took, paged.say) == ("stopped", None, WENT)
    after = world.ask_of(checkout)
    assert after.pages[0].ended == "stopped"
    assert [(one.state, one.went_alone) for one in after.questions] == [
        ("withdrawn", True),
        ("withdrawn", True),
    ]
    # A talk's ask was never sent: it owes no withdrawal, now or after a receipt.
    assert (after.held_withdrawal, after.due, fake.messages) == (None, (), [])
    picks = lems(world.read(checkout))
    assert [(one.what, one.chose, one.why) for one in picks] == [
        (
            "Which export form, A or B?",
            "A",
            f"the task goes alone: ask {ask.id}, question 1",
        ),
        (
            "Keep the empty cell? (y/n)",
            "Yes",
            f"the task goes alone: ask {ask.id}, question 2",
        ),
    ]


def test_go_alone_over_the_criteria_page_withdraws_it_and_the_approval_without_him_logs_a_decision(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac
) -> None:
    path = criteria_asked(checkout, fake)
    ask = world.ask_of(checkout)
    fake.rounds = 5
    tree.then = worded(checkout, fake, "alone")
    paged = pages.shown(checkout, ask.id, mac)
    assert (paged.ended, paged.say) == ("stopped", WENT_CRITERIA)
    record = world.read(checkout)
    (withdrawn,) = record.task.asks[0].questions
    assert (withdrawn.state, withdrawn.went_alone, withdrawn.answer) == (
        "withdrawn",
        True,
        None,
    )
    # No pick for the criteria: they still wait, for the approval without him.
    assert lems(record) == []
    assert waits.hold_of(record.task) is not None
    read_by_the_personas(checkout, path)
    before = world.read(checkout).revision
    made = approve.approved(checkout, world.SLUG, approve.Asked(by="alone", path=path))
    after = world.read(checkout)
    assert after.revision == before + 1
    assert made.by == "alone"
    assert after.task.criteria.approvals[-1].number == made.number
    (decision,) = lems(after)
    assert (decision.what, decision.chose, decision.why) == (
        alone_decision.WHAT,
        "the criteria as written, approved without the owner",
        f"the task goes alone: ask {ask.id}",
    )


def test_under_busy_the_page_of_criteria_somebody_else_wrote_stays_open(
    checkout: Path, fake: Pages
) -> None:
    someone = Shape(type="feat", why="a ticket", track="full", someone_else=True)
    criteria_asked(checkout, fake, someone)
    world.opened(checkout, world.ask_of(checkout))
    worded(checkout, fake, "busy")()
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["open"]
    assert (after.pages[0].ended, after.due, fake.stopped) == (None, (), [])
