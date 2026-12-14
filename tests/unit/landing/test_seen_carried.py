"""A should the owner set aside with `lem land file --seen` stays set aside when a later review
round carries it word for word (`filing_plan.places_of`, `filing_marks.carried`), the input of
must-fix 1 of review 1 of no-worth-no-files-are-left: review 1 files its should r1.1 as an item,
the owner says it is under the bar, a builder removes the item, review 2 still sees the defect
and numbers it r2.1, and `--seen r1.1` is recorded. `file` gives r2.1 the owner's line and writes
no item for it."""

from msgspec.structs import replace

from lem.model.landing import filing
from lem.model.landing.filing_flags import Flags
from lem.model.landing.filing_place import Shelf
from lem.records.landing.review import Filed, Finding
from unit.landing.worlds import PREPARED, REVIEWED, task, world

SHOULD = Finding(
    id="r1.1",
    level="should",
    where="src/app/note.py:write",
    title="a note over 10000 characters loses its end",
    what="lem task note t --text with 50000 characters keeps the first 10000",
    against="over",
    why="it damages data",
)
CARRIED = replace(SHOULD, id="r2.1")
LINE = (
    "`src/app/note.py:write`: a note over 10000 characters loses its end; under: the owner: "
    "no note is that long"
)
SET_ASIDE = Filed(finding="r1.1", disposition="seen", line=LINE)


def test_a_carried_should_the_owner_set_aside_keeps_his_line_and_gets_no_item() -> None:
    first = replace(REVIEWED, findings=(SHOULD,), to_file=("r1.1",))
    second = replace(REVIEWED, attempt=2, findings=(CARRIED,), to_file=("r2.1",))
    record = task(**{**PREPARED, "reviews": (first, second), "filed": (SET_ASIDE,)})
    placed = filing.decide(record, world(), Shelf(folder="docs/backlog"), Flags())
    assert isinstance(placed, filing.Placed), placed
    assert placed.writes == ()
    assert placed.filed == (Filed(finding="r2.1", disposition="seen", line=LINE),)
