"""The steps of a criterion's case on the tab Criteria and decisions, as the page draws them: each
step with the one number its criteria file gives it, a label between two runs ("After:") with no
number, and a criterion with no case with no list at all."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fixtures.board import columns, frame, panel
from fixtures.board.receipt import SLUG
from lem.board.inputs.page import Page
from lem.board.pages import render
from lem.board.views import owed
from lem.board.views.criteria.tab import criteria
from unit.board.pages.markup import Node, Parsed
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import Seen, World
    from lem.records.criterion import Criterion

CASE = (
    "1. The Mac mini runs Lem 0.4.2.",
    "2. The owner sees:",
    "After:",
    "1. The Mac mini runs Lem 0.4.25.",
    "3. Its board shows the task.",
    "Then the owner reads",
    "1. The owner opens the tab.",
)


def cased(all_of: tuple[Criterion, ...]) -> tuple[Criterion, ...]:
    """The criteria with the first one's case set to `CASE`."""
    return (replace(all_of[0], case=CASE), *all_of[1:])


def with_case(seen: Seen) -> Seen:
    """The refund line with `CASE` as the case of its first criterion, approved as it stands."""
    stated = seen.record.task.criteria
    approvals = tuple(
        replace(one, criteria=cased(one.criteria)) for one in stated.approvals
    )
    changed = replace(stated, criteria=cased(stated.criteria), approvals=approvals)
    task = replace(seen.record.task, criteria=changed)
    return replace(seen, record=replace(seen.record, task=task))


def drawn(found: World, seen: Seen) -> Node:
    """The tab Criteria and decisions of `seen`, as the page draws it."""
    tab = replace(panel.CRITERIA_TAB, criteria=criteria(found, seen))
    page = Page(frame=frame.FRAME, tasks=columns.TASKS, panel=tab)
    return Parsed(render.section("fragment.html", page)).root


def body_of(page: Node, number: int) -> Node:
    """The body under criterion `number`'s sentence."""
    return page.one(id_=f"criterion-{number}").one(cls="dec-body")


def steps_of(body: Node) -> list[str]:
    """The words of each step of each run, in order."""
    return [step.words() for run in body.all(cls="case") for step in run.all(tag="p")]


def test_each_step_shows_the_one_number_its_file_gives_it(tmp_path: Path) -> None:
    found = world(tmp_path)
    body = body_of(drawn(found, with_case(owed.seen(found, SLUG))), 1)
    assert steps_of(body) == [
        "1. The Mac mini runs Lem 0.4.2.",
        "2. The owner sees:",
        "1. The Mac mini runs Lem 0.4.25.",
        "3. Its board shows the task.",
        "Then the owner reads",
        "1. The owner opens the tab.",
    ]
    assert body.all(tag="ol") == [] and body.all(tag="li") == []
    assert "1. 1." not in body.words()
    numbers = [
        mark.words() for run in body.all(cls="case") for mark in run.all(tag="b")
    ]
    assert numbers == ["1.", "2.", "1.", "3.", "1."]


def test_a_label_between_two_runs_shows_with_no_number(tmp_path: Path) -> None:
    found = world(tmp_path)
    body = body_of(drawn(found, with_case(owed.seen(found, SLUG))), 1)
    labels = body.all(tag="h4")
    assert [label.words() for label in labels] == ["After:"]
    assert labels[0].has("case-label")
    runs = body.all(cls="case")
    assert len(runs) == 2
    assert all("After:" not in run.words() for run in runs)
    kids = [kid for kid in body.children if not isinstance(kid, str)]
    at = kids.index(labels[0])
    assert kids[at - 1] is runs[0] and kids[at + 1] is runs[1]


def test_a_criterion_with_no_case_shows_no_steps(tmp_path: Path) -> None:
    found = world(tmp_path)
    body = body_of(drawn(found, with_case(owed.seen(found, SLUG))), 2)
    assert body.all(cls="case") == []
    assert body.all(tag="h4") == [] and body.all(tag="ol") == []
