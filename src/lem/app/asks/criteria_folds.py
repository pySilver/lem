"""The parts of the criteria page beside the criteria and the cards (criterion 1 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): what Lem writes inside the
question, the read's line, the code check's line (the session's, or Lem's own when no grilling read
this text) and what the session left out or took as given
(`docs/plans/2026-12-09-lem-proposes-the-split.md`, criteria 9 and 10), and the closed folds of the
task's `directions.md`, the panel's `criteria-read.md` and the grilling. Each line that would open a
block of the Inbox is unblocked. What Lem writes inside the question and the folds of
`directions.md` and `criteria-read.md` are checked for a fence left open, since a fence that never
closes would cover what comes after it; the grilling's fold is the last part of the page, so it
covers nothing, and the whole ask's check of its blocks (`criteria_draft.checked`) reads it.
"""

from typing import TYPE_CHECKING

from lem.app.asks import criteria_parts
from lem.app.criteria.grilled_words import grilled_of
from lem.model.asks import criteria_above, criteria_cards, criteria_page, read_words
from lem.model.criteria import inbox_fences
from lem.model.criteria.unblocked import unblocked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.criteria.where import Here
    from lem.records.criterion import Criterion
    from lem.records.task import Task

DIRECTIONS = "directions.md"
READ = "criteria-read.md"


def file_of(folder: Path, name: str) -> str | None:
    """The file `name` of the task's folder `folder`, or None when there is none."""
    path = folder / name
    return path.read_text(encoding="utf-8") if path.is_file() else None


def folded(text: str | None, name: str) -> str | None:
    """A text a fold shows, each line that would open a block unblocked and checked for a
    fence left open; None with no text."""
    if text is None or not text.strip():
        return None
    shown = unblocked(text)
    inbox_fences.checked(shown, name)
    return shown


def page_of(
    here: Here,
    task: Task,
    cards: criteria_cards.Cards | None,
    other: str | None = None,
    criteria: tuple[Criterion, ...] = (),
) -> criteria_page.Page:
    """The parts of the page beside the criteria `criteria` of `task`: inside the question,
    with Lem's proposal of their parts and the line that says why its request is not the
    owner's own sentence for the reason `other` (`app/criteria/mode.py`, `not_his`), the read's
    line, the code check's line, what was left out or taken as given, the cards and the three
    folds."""
    inside = criteria_above.inside_of(task, other, criteria)
    inbox_fences.checked(inside, "the owner's note")
    directions = criteria_above.directions_of(file_of(here.folder, DIRECTIONS))
    own = criteria_parts.grilled_of(here, task).line()
    said = cards.verdict if cards else None
    return criteria_page.Page(
        inside=inside,
        read=read_words.read_line(task),
        verdict=own or said,
        left_out=cards.left_out if cards else None,
        cards=criteria_cards.shown(cards) if cards else None,
        directions=folded(directions, DIRECTIONS),
        readers=folded(file_of(here.folder, READ), READ),
        code_check=grilled_of(here.folder, task),
    )
