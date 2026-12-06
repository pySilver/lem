"""The criteria of the criteria page with each change marked in place (the plan talk of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, question 11; the form of its
criterion 5): a mark after a criterion's sentence with its lines under it, a removed criterion
where its number stood or after the last one, and the load before under the load."""

from lem.model.asks.criteria_marks import marked
from lem.model.asks.marks_edits import Mark, Marks, Removed

TEXT = """# A plan

## Acceptance criteria

Size: full, because the board's row and its page change.

1. The board shows each task in one row,
   on every page of it:
   1. The owner opens the board.
   2. Each task has one row.
2. The row shows the owner.

## The load

40 tasks on one board.

## Tasks
"""


def test_a_changed_criterion_keeps_its_case_under_the_line_of_its_text_before() -> None:
    marks = Marks(
        marks=(
            Mark(number=1, said="changed", under=("Before: The board shows rows.",)),
        )
    )
    said = marked(TEXT, marks)
    assert (
        "1. The board shows each task in one row,\n   on every page of it: (changed)\n\n"
        "   Before: The board shows rows.\n\n   1. The owner opens the board." in said
    )
    assert said.count("(changed)") == 1


def test_a_mark_of_an_added_criterion_names_it_and_adds_no_line() -> None:
    said = marked(TEXT, Marks(marks=(Mark(number=2, said="added"),)))
    assert "2. The row shows the owner. (added)\n\n## The load" in said


def test_a_removed_criterion_past_the_last_number_stands_after_the_last_criterion() -> (
    None
):
    said = marked(TEXT, Marks(removed=(Removed(number=3, text="The row is blue."),)))
    assert (
        "2. The row shows the owner.\n\nBefore, criterion 3: The row is blue. (removed)\n\n"
        "## The load" in said
    )


def test_the_load_before_stands_under_the_load_and_a_removed_load_gets_its_own_part() -> (
    None
):
    moved = marked(TEXT, Marks(moved=True, load_before="20 tasks on one board."))
    assert (
        "40 tasks on one board.\n\nBefore:\n\n> 20 tasks on one board.\n\n## Tasks"
        in moved
    )
    added = marked(TEXT, Marks(moved=True))
    assert "40 tasks on one board.\n\nBefore: no load part.\n\n## Tasks" in added
    bare = TEXT.replace("## The load\n\n40 tasks on one board.\n\n", "")
    removed = marked(bare, Marks(moved=True, load_before="20 tasks."))
    assert removed.endswith("## The load (removed)\n\n> 20 tasks.")


def test_a_text_with_no_mark_stays_as_it_is() -> None:
    assert marked(TEXT, Marks()) == TEXT
