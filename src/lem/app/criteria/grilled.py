"""`lem criteria grilled`: what the grilling of the criteria found, as every reader shows it:
the owner's page, the criteria's question in his Inbox, the lead and the pull request
(`stages/interview.md`, step 6; `prompts/lead.md`).

It compares the criteria the grilling read with `criteria.md` of the task's folder, the text his
page shows, while they wait for his yes or before any approval, and else with those of his newest
approval, so that each reader is told when they changed after the grilling: a change of his does
not start the grilling again. An approval before the wait (the fast track's, before a move to the
standard track) is not what the wait shows.
"""

from typing import TYPE_CHECKING

from lem.app.criteria import texts, where
from lem.kernel.errors import Refusal
from lem.model.criteria import grill_lines, rewrites, waits
from lem.model.criteria.approve import untested_criterion
from lem.model.criteria.digest import of_texts

THE_CRITERIA = "the criteria"

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.criteria.read import Sheet
    from lem.records.task import Task


def marks_now(task: Task, sheet_path: Path) -> grill_lines.Marks | None:
    """The marks of the criteria a reader shows: those of `criteria.md` of the task's folder
    (`sheet_path`) while they wait for the owner's yes or before any approval, else the newest
    approval's; a file that does not read has a mark no grilling has, so the reader says the
    criteria changed. A persona's rewrite taken since the grilling is no change."""
    approved = grill_lines.approved_marks(task)
    waiting = approved is None or waits.pending(task) is not None
    if not waiting or not sheet_path.is_file():
        return approved
    try:
        sheet = texts.sheet_at(sheet_path, THE_CRITERIA)
    except Refusal:
        return "", None
    return rewrites.grilled(task, marks_of(sheet), sheet.size, sheet.criteria)


def marks_of(sheet: Sheet) -> tuple[str, str | None]:
    """The mark of the criteria of `sheet` as an approval keeps it, and their load."""
    kept = tuple(map(untested_criterion, sheet.criteria))
    return of_texts(sheet.size, kept), sheet.load.text or None


def told_of(here: where.Here) -> grill_lines.Told:
    """What the task's grilling found, as its readers show it."""
    task = here.read().task
    return grill_lines.told(task, marks_now(task, here.sheet))


def grilled(folder: Path, slug: str) -> grill_lines.Told:
    """`lem criteria grilled SLUG`."""
    return told_of(where.here_of(folder, slug))


def told_in(task: Task, folder: Path) -> grill_lines.Told:
    """What the grilling of `task`, as a reader holds it, found; `folder` is the task's."""
    return grill_lines.told(task, marks_now(task, folder / where.NAME))
