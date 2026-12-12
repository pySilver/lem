"""A change from the owner's note that moves only a part heading's mark is a change
(`docs/plans/2026-12-12-split-names-what-each-part-needs.md`, task 1, criterion 8): his order of
parts in words becomes `(after ios-save-button)` in a part's heading, and reaches his yes only as
a change. The same criteria under the same headings on both sides stay no change.

The case calls the model's rule of a change with the two sides of a note as `lem criteria
change` parses its files, and compares the code of its refusal, or `taken`."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from fakes.records import record
from lem.kernel.errors import Refusal
from lem.model.criteria import change
from lem.model.criteria.read import sheet_of
from lem.records.criteria import Change

if TYPE_CHECKING:
    from lem.model.criteria.read import Sheet

NOW = datetime(2026, 12, 12, 10, 0, tzinfo=UTC)
TAKEN = "taken"
NOTE = "the Android list after the iOS button"
INDEPENDENT = "(independent)"
AFTER_IOS = "(after ios-save-button)"
PAGE = """## Acceptance criteria

Size: full, because the server, the iOS app and the Android app save items.

### save-endpoint: the server saves an item

1. The server saves an item: a POST of item 7 answers 201, and item 7 is saved.

### ios-save-button: the iOS app saves the item it shows (independent)

2. The iOS app saves the item it shows: a tap on Save of item 7 saves item 7.

### android-saved-list: the Android app lists the saved items (independent)

3. The Android app lists the saved items: items 7 and 9 saved show 2 rows.
"""
# His page, and the page his note asks for: only the mark of the third heading moves.
ANSWERED = PAGE
ORDERED = PAGE.replace(
    f"lists the saved items {INDEPENDENT}", f"lists the saved items {AFTER_IOS}"
)


def sheet(text: str) -> Sheet:
    return sheet_of(text, "criteria.md")


def outcome(after: str) -> str:
    """The code of the refusal of the change from ANSWERED to `after`, or `taken`."""
    task = record("saved-items", status="shaping").task
    noted = Change(at=NOW, text=ANSWERED, words=NOTE, before="mark-before")
    try:
        change.changed(
            task,
            sides=(sheet(ANSWERED), sheet(after)),
            change=noted,
            shown="mark-after",
        )
    except Refusal as refusal:
        return refusal.code
    return TAKEN


def test_a_change_of_one_headings_mark_only_is_a_change() -> None:
    assert ORDERED != ANSWERED
    assert [outcome(ORDERED), outcome(ANSWERED)] == [TAKEN, "unchanged"]
