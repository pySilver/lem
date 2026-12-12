"""The asks carry their explainer (task 2 of `docs/plans/2026-12-07-explainer-at-each-approval.md`):
criterion 1, a page that reaches the owner has its explainer page before it reaches him, and one
with none is stopped, the ask of a change of a criterion that shows a picture among them."""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import explained, page_start
from lem.app.asks.change_put import Asking
from lem.app.asks.page_where import Where
from lem.app.criteria import approve
from lem.app.decisions import criterion
from lem.app.decisions.writing import updated
from lem.kernel.errors import Refusal
from lem.model.decisions.criterion import Asked
from lem.records.asks import Ask
from lem.records.decisions import Breaker, Taken
from lem.store import places
from unit.asks import world
from unit.criteria import world as criteria_world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk: a line waits in the session, and a page goes to
    the task's Inbox thread."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def where_of(checkout: Path) -> Where:
    """The task as `lem ask page` finds it."""
    folder = world.folder_of(checkout)
    return Where(state=checkout / places.STATE, slug=world.SLUG, folder=folder)


def put_refused(
    checkout: Path, fake: FakePlannotator, text: str, named: explained.Named
) -> Refusal:
    """The refusal of the put of `text` with the explainer `named` names."""
    path = world.ask_file(checkout.parent / "session", text)
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, path, named=named)
    return refused.value


# ---- criterion 1: the interview's page has its explainer before it reaches him ----


def test_criterion_1_a_page_with_no_explainer_is_stopped_and_nothing_stays(
    checkout: Path, fake: FakePlannotator
) -> None:
    refusal = put_refused(checkout, fake, world.INTERVIEW_ASK, explained.NONE)
    assert refusal.code == "explainer-missing"
    assert "names no explainer page" in refusal.why
    assert world.read(checkout).task.asks == ()
    assert not any((world.folder_of(checkout) / "ask").glob("*"))
    assert fake.messages == []


def test_criterion_1_a_page_of_the_release_before_in_the_session_opens(
    checkout: Path, fake: FakePlannotator
) -> None:
    path = world.ask_file(checkout.parent / "session", world.INTERVIEW_ASK)
    ask = world.session_page(checkout, path)
    assert (ask.place, ask.explainer) == ("session", "question-1.html")
    opened = page_start.checked(where_of(checkout), ask.id, fake, again=False)
    assert opened.id == ask.id


# ---- criterion 1: the ask of a change of a criterion that shows a picture is a page ----

WAS = 'An order with no gift note has an empty cell, not the word "None".'
NOW = "An order with no gift note has an empty cell."
PICTURE = "![The row](media/row.png)"
# The owner's help on breaker 1, the decision that led to the change.
HELP = 2


@pytest.fixture
def pictured(tmp_path: Path) -> Path:
    """A building task with approved criteria, its criterion 2 with a picture of the task's
    `media/`, stopped at breaker 1, which the owner's help, decision 2, settled."""
    found = criteria_world.workspace(tmp_path / "shop")
    slug = criteria_world.SLUG
    criteria_world.task(found, status="building")
    text = FULL.replace(f"{WAS}\n", f"{WAS}\n   {PICTURE}\n")
    sheet = criteria_world.sheet(found, text)
    approve.approved(found, slug, approve.Asked(by="owner", path=sheet))
    stopped = Breaker(
        id=1,
        at=criteria_world.EARLY,
        cause="criteria",
        what="The empty cell",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    helped = Taken(
        id=HELP,
        at=criteria_world.EARLY,
        what="The empty cell",
        chose="drop the word None from the criterion",
        why="his words",
        by="owner",
        breaker=1,
    )
    decided = (*criteria_world.read(found).task.decisions, stopped, helped)
    updated(
        found / places.STATE,
        slug,
        lambda found_record: msgspec.structs.replace(
            found_record,
            task=msgspec.structs.replace(found_record.task, decisions=decided),
        ),
    )
    picture = world.folder_of(found, slug) / "media" / "row.png"
    picture.parent.mkdir()
    picture.write_bytes(b"\x89PNG row")
    return found


def pictured_change() -> Asked:
    """His help's change of criterion 2, whose picture makes its ask a page
    (`model/asks/kind.py`)."""
    return Asked(
        how="changed",
        number=2,
        was=f"{WAS}\n{PICTURE}",
        now=f"{NOW}\n{PICTURE}",
        why="the owner's help on breaker 1",
        decision=HELP,
    )


def test_criterion_1_a_change_whose_criterion_holds_a_picture_is_stopped_without_its_explainer(
    pictured: Path,
) -> None:
    """Review 2 of explainer-at-each-approval, must-fix 1: nothing of the change is written."""
    fake = FakePlannotator(inbox_runs=False)
    slug = criteria_world.SLUG
    before = criteria_world.read(pictured)
    asking = Asking(typed=True, claude=world.SESSION)
    with pytest.raises(Refusal) as refused:
        criterion.recorded(pictured, slug, pictured_change(), (asking, fake))
    assert refused.value.code == "explainer-missing"
    assert "is a page for the owner" in refused.value.why
    assert criteria_world.read(pictured) == before
    assert not (world.folder_of(pictured, slug) / "ask").exists()
    assert fake.messages == []


# ---- the two-release rule: an ask of the release before names no explainer ----


def test_an_ask_of_the_release_before_reads_with_no_explainer_and_keeps_its_keys() -> (
    None
):
    old = msgspec.json.decode(msgspec.json.encode(world.OLD_ASK), type=Ask)
    assert old.explainer is None
    written = json.loads(msgspec.json.encode(old))
    assert "explainer" not in written
    assert world.keys_of(world.OLD_ASK) <= world.keys_of(written)
