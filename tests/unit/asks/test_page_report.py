"""What `lem ask page` reports for each close of Lem's, by its cause (criterion 7 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 2; `model/asks/page_cause.py`): the
record keeps today's ends, `stopped` for every close of Lem's, so that a `lem ask page` of Lem
0.4.23 still reads them; the report says `withdrawn` for a close with no word of his, `stopped`
only after "go alone" or "busy", and `answered` after his answer from the terminal or, for an ask
of 0.4.23, from the Inbox. A talk's ask that Lem withdraws owes no withdrawal in an Inbox that
never had it. The page's program and agterm's tree are the fakes of `pages.py`: an act of the
case runs at the tree's first look, while the page runs."""

import json
from functools import partial
from typing import TYPE_CHECKING, get_args

import msgspec
import pytest

from lem.app.asks import close, criteria_put, due, took_typed
from lem.app.asks.took_out import Typed
from lem.app.criteria import change
from lem.app.decisions.writing import updated
from lem.model.asks import kept, page_cause
from lem.ports.plannotator_pages import Dismissed
from lem.records.ask_steps import Ended
from lem.records.asks import Ask
from lem.store import places, tasks
from unit.asks import pages, world
from unit.asks.talk_pages import criteria_asked, put, worded
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from unit.asks.pages import Pages, Tree

ENDS = get_args(Ended.__value__)
WITHDREW = "Lem withdrew the questions, and closed the page."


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


def test_an_ask_of_a_talk_that_lem_ask_close_withdraws_owes_no_withdrawal(
    checkout: Path, fake: Pages, tmp_path: Path
) -> None:
    world.task(checkout)
    ask = put(checkout, fake, tmp_path)
    close.close(checkout, world.SLUG, (ask.id, "the task was dropped"), fake)
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["withdrawn", "withdrawn"]
    assert (after.held_withdrawal, after.due) == (None, ())


@pytest.mark.parametrize("how", ["close", "asked-again"])
def test_lem_ask_page_reports_withdrawn_for_a_close_with_no_word_of_his(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path, how: str
) -> None:
    state = checkout / places.STATE
    if how == "close":
        world.task(checkout)
        ask = put(checkout, fake, tmp_path).id
        tree.then = partial(close.close, checkout, world.SLUG, (ask, "dropped"), fake)
    else:
        criteria_asked(checkout, fake)
        ask = world.ask_of(checkout).id
        changed = world.ask_file(tmp_path / "session", FULL.replace("1042", "1043"))

        def again() -> None:
            change.changed(checkout, world.SLUG, changed, "order 1043 is the case")
            criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
            due.ran(state, world.SLUG, fake)

        tree.then = again
    fake.rounds = 5
    paged = pages.shown(checkout, ask, mac)
    assert (paged.ended, paged.say) == ("withdrawn", WITHDREW)
    (page,) = next(one for one in world.read(checkout).task.asks if one.id == ask).pages
    assert page.ended == "stopped"


@pytest.mark.parametrize("said", ["typed", "alone", "close"])
def test_a_record_the_new_code_writes_for_each_cause_holds_an_end_of_the_release_before(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path, said: str
) -> None:
    world.task(checkout)
    ask = put(checkout, fake, tmp_path).id
    acts = {
        "typed": partial(
            took_typed.took,
            checkout,
            world.SLUG,
            Typed(question=f"{ask}/1", words="A"),
            fake,
        ),
        "alone": worded(checkout, fake, "alone"),
        "close": partial(close.close, checkout, world.SLUG, (ask, "dropped"), fake),
    }
    fake.rounds = 5
    tree.then = acts[said]
    pages.shown(checkout, ask, mac)
    raw = json.loads((world.folder_of(checkout) / tasks.RECORD).read_text())
    ends = [page["ended"] for page in raw["task"]["asks"][0]["pages"]]
    assert ends == ["stopped"]
    assert set(ends) <= set(ENDS)


def test_the_page_of_an_ask_of_0_4_23_that_his_inbox_reply_closed_reports_answered(
    checkout: Path,
) -> None:
    world.task(checkout)
    old = msgspec.json.decode(msgspec.json.encode(world.OLD_ASK), type=Ask)
    updated(checkout / places.STATE, world.SLUG, lambda found: kept.kept(found, old))
    assert page_cause.cause_of(world.ask_of(checkout), 1) == "answered"
