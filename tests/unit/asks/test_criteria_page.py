"""The criteria page of `docs/plans/2026-12-09-lem-proposes-the-split.md`, task 3: Lem's proposal
of the parts in the question for criteria in groups, with the way to refuse it (criterion 1), and
the code check's one line, with a card for the obstacle it names as stopping a criterion and every
other obstacle only in the closed fold (criterion 9)."""

from functools import partial
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.criteria import grilled
from lem.app.decisions.writing import updated
from lem.kernel.errors import Refusal
from lem.records.grilling import Grilling
from lem.store import places
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = world.SLUG

# Criterion 1: the ask "the board gets a search box, a saved-filter list and a share link", its
# criteria in a group for each part.
GROUPED = """## Acceptance criteria

Size: full, because the board gets three outcomes, each one pull request.

### search-box: the board gets a search box

1. The board's search box finds a task by a word of its ask: "login" finds fix-the-login.

### saved-filters: the board keeps saved filters

2. A filter the owner saves stays in the board's filter list after a reload.

### share-link: the board shares a filter by a link

3. A link of a saved filter opens the board with that filter on another machine.
"""
# Criterion 9's criteria: the ask "the export keeps the notes of an order in their order".
FLAT = """## Acceptance criteria

Size: full, because the export changes its order and two readers of it.

1. The export keeps the notes of an order in their order: notes 3, 1, 2 come out as 3, 1, 2.
2. An order with no note has an empty cell.
3. The export of one month still ends in under a minute.
"""
# Criterion 9's case: two readers, two obstacles; the one in board/rows.py stops criterion 3.
ROWS = "board/rows.py:88"
CLOCK = "kernel/clock.py:12"
STOPS = "Code check: One obstacle stops criterion 3: board/rows.py"
CARD = """### Obstacle 1: board/rows.py stops criterion 3

The board draws a row of each task, and a row has no place for a filter's link yet.

- O1a: add the link to the row: one more column, a day of work.
- O1b: show the link in the task's panel only: no change of the row.

Lem's read: O1b.
"""


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A main checkout with Lem set up, and no task yet."""
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def cards_file(checkout: Path, *parts: str) -> Path:
    """The session's cards file of `parts`, outside the task's folder."""
    return world.ask_file(checkout.parent / "session", "\n".join(parts), "cards.md")


def grill(number: int, *obstacles: tuple[str, int]) -> dict:
    """One reader's grilling with the obstacles `obstacles`, each a place and the criterion it
    touches, as the record keeps it."""
    return {
        "number": number,
        "name": f"reader {number}",
        "seat": "claude/opus:high" if number == 1 else "codex/gpt:high",
        "agent": f"agent-{number}",
        "started": "2026-12-09T08:00:00Z",
        "ended": "2026-12-09T08:05:00Z",
        "obstacles": [
            {"criteria": [criterion], "place": place, "means": f"{place} is in the way"}
            for place, criterion in obstacles
        ],
    }


def grilled_task(checkout: Path, text: str, *grills: dict) -> None:
    """The task with its criteria `text` waiting for the owner's yes, and a grilling of those
    criteria by the readers `grills`."""
    world.criteria_task(checkout, text)
    task = world.read(checkout).task
    marks = grilled.marks_now(task, world.folder_of(checkout) / "criteria.md")
    assert marks is not None
    digest, load = marks
    found = msgspec.convert(
        {
            "started": "2026-12-09T08:00:00Z",
            "digest": digest,
            "load": load,
            "criteria": 3,
            "grills": list(grills),
        },
        Grilling,
    )
    updated(checkout / places.STATE, SLUG, partial(with_grilling, grilling=found))


def with_grilling(found: Record, grilling: Grilling) -> Record:
    """The record `found` with the grilling `grilling` of its criteria."""
    criteria = msgspec.structs.replace(found.task.criteria, grilling=grilling)
    task = msgspec.structs.replace(found.task, criteria=criteria)
    return msgspec.structs.replace(found, task=task)


def put_text(checkout: Path, fake: FakePlannotator, cards: Path | None = None) -> str:
    """The stored question of the criteria's ask that `lem ask put --criteria` wrote."""
    world.put_criteria(checkout, SLUG, world.SESSION, fake, cards)
    ask = world.ask_of(checkout)
    return (world.folder_of(checkout) / ask.path).read_text(encoding="utf-8")


def put_refused(checkout: Path, fake: FakePlannotator, cards: Path | None) -> Refusal:
    """The refusal of the criteria's ask with the cards `cards`; nothing of it is written."""
    with pytest.raises(Refusal) as refused:
        world.put_criteria(checkout, SLUG, world.SESSION, fake, cards)
    assert world.read(checkout).task.asks == ()
    return refused.value


def question_of(text: str) -> str:
    """The question block of the stored criteria's ask."""
    start = text.index(":::question")
    return text[start : text.index("\n:::\n", start)]


# ---- criterion 1: Lem proposes the parts of grouped criteria ----


def test_grouped_criteria_open_with_lems_proposal_and_the_way_to_refuse_it(
    checkout: Path, fake: FakePlannotator
) -> None:
    world.criteria_task(checkout, GROUPED)
    question = question_of(put_text(checkout, fake))
    assert "three parts" in question
    assert "One pull request" in question


# ---- criterion 9: the code check's one line ----


def test_the_obstacle_that_stops_a_criterion_has_its_card_and_the_other_is_folded(
    checkout: Path, fake: FakePlannotator
) -> None:
    grilled_task(checkout, FLAT, grill(1, (ROWS, 3)), grill(2, (CLOCK, 1)))
    refusal = put_refused(checkout, fake, cards_file(checkout, STOPS))
    assert refusal.code == "criteria-cards"
    text = put_text(checkout, fake, cards_file(checkout, STOPS, "", CARD))
    fold = text.index("<summary>What the code check found</summary>")
    line = text.index(STOPS)
    assert text.index(":::\n") < line < text.index("## Acceptance criteria")
    assert text.count("### Obstacle ") == 1
    assert text.index("O1a") < text.index("O1b") < fold
    assert text.index(CLOCK) > fold
