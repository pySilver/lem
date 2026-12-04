"""The one rule that reads the owner's answer to the criteria, on their page and in the Inbox
(criterion 5 of `docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer"):

- Approve, or Yes, with no note is his yes;
- No with no note is his No, with the words "No, with no note";
- a note of his, with any pick or with none, is for the session's read: a note that names a
  criterion or the set's scope is his No, also in doubt; one that only gives a direction goes
  into `directions.md` and is his yes with Approve or Yes; with an explicit No it is his No with
  that note, and the session asks again on the same criteria (`lem criteria change
  --unchanged`); with no pick and no Approve the criteria still wait for his own Yes;
- a closed page, or no pick and no note, is neither.

Whether a note names a criterion or only gives a direction is the session's judgment, not
code's: Lem reads the pick and whether there is a note, and does what the rule says when there
is none; with a note it prints the note and records nothing.
"""

from typing import Literal

type Reading = Literal["yes", "no", "note", "none"]

PICK_YES = "Yes"
PICK_NO = "No"
# His No with no note, as the criteria's wait records it.
BARE_NO = "No, with no note"


def reading(pick: str | None, notes: tuple[str, ...], *, approved: bool) -> Reading:
    """How his answer reads: `pick` is the option he picked or None, `notes` his notes on the
    page, on the question and in his replies, and `approved` whether he pressed Approve."""
    if any(note.strip() for note in notes):
        return "note"
    if pick == PICK_NO:
        return "no"
    if pick == PICK_YES or (approved and pick is None):
        return "yes"
    return "none"
