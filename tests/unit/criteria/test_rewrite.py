"""A persona's rewrite of a criterion's sentence (X064 of the merged list of 2026-12-08, part 3):
it replaces only that sentence, keeps its case, is on record, and is refused after an approval.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.criteria import approve, rewrite
from lem.app.decisions.writing import updated
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import digest, waits
from lem.model.criteria.read import sheet_of
from lem.model.criteria.rewrite import Asked
from lem.records.approvals import PersonaRead
from lem.records.criteria import Criteria
from lem.store import places
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.criterion import Criterion
    from lem.records.record import Record

TEXT = """## Acceptance criteria

Size: full, because the export gets a new column and two readers of it.

1. A CSV export holds the gift note of an order: order 1042 with the note "for Ania" has
   that text in its row.
2. An order with no gift note has an empty
   cell.
   1. The clerk exports the orders of May.
   2. Order 1043 has no note, and its cell is empty.

   ```mermaid
   flowchart TD
     A["order"] --> B["cell"]
   ```
3. The export ends in under a minute.

## The load

40,000 orders a month.
"""
ASKED = Asked(
    number=2,
    was="An order with no gift note has an empty cell.",
    now='An order with no gift note has an empty cell, never the word "None".',
    by="Ania",
)


def read_of(text: str) -> PersonaRead:
    """A read of the criteria `text` that flagged criterion 2."""
    sheet = sheet_of(text, "criteria.md")
    return PersonaRead(
        by="lem",
        started=world.EARLY,
        ended=world.EARLY + timedelta(minutes=3),
        asked=3,
        answered=3,
        families=("opus",),
        criteria=len(sheet.criteria),
        flagged=1,
        flagged_on=(2,),
        digest=digest.of_texts(sheet.size, sheet.criteria),
    )


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found, hold=world.WAITS, criteria=Criteria(reads=(read_of(TEXT),)))
    world.sheet(found, TEXT)
    return found


def criteria_of(checkout: Path) -> tuple[Criterion, ...]:
    """The criteria the task's `criteria.md` says now."""
    path = world.sheet_path(checkout)
    return sheet_of(path.read_text(encoding="utf-8"), path.name).criteria


def test_a_rewrite_replaces_only_its_sentence_keeps_its_case_and_is_on_record(
    checkout: Path,
) -> None:
    before = criteria_of(checkout)
    said = rewrite.taken(checkout, world.SLUG, ASKED)
    after = criteria_of(checkout)
    (kept,) = world.read(checkout).task.criteria.rewrites
    assert (kept.number, kept.now, kept.by) == (said.number, said.now, said.by)
    assert (after[1].text, after[1].case, after[1].chart) == (
        kept.now,
        before[1].case,
        before[1].chart,
    )
    assert (after[0], after[2]) == (before[0], before[2])


def asked_again(record: Record) -> Record:
    """The record whose criteria wait for his yes again, on the file as it is: only the
    approval stands in the rewrite's way."""
    shown = digest.shown(TEXT.encode())
    task = waits.asked(record.task, clock.now(), waits.UNCHANGED, shown)
    return replace(record, task=task)


def test_a_rewrite_after_an_approval_is_refused(checkout: Path) -> None:
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner"))
    updated(checkout / places.STATE, world.SLUG, asked_again)
    before = criteria_of(checkout)
    code = "taken"
    try:
        rewrite.taken(checkout, world.SLUG, ASKED)
    except Refusal as refusal:
        code = refusal.code
    task = world.read(checkout).task
    assert (code, task.criteria.rewrites) == ("approved", ())
    assert criteria_of(checkout) == before
