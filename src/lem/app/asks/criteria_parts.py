"""The session's cards of the criteria page, the file of `lem ask put SLUG --criteria --cards
FILE`, read and checked as an ask's file is, before anything is written. The other parts of the
page are `criteria_folds.py`'s.

The cards file opens no block of the Inbox (a `:::` line), leaves no code fence open, and names
only pictures that are there; each picture is then named by its absolute path, so that the ask's
stored file copies it as it copies one of `criteria.md`. Its cards have their form and their
limits (`model/asks/criteria_cards.py`), and the ask needs a card for each criterion the newest
read of this text doubts and for each obstacle of a grilling of this text
(`model/asks/criteria_needs.py`), unless the criteria are the fast track's one criterion, a line,
which takes no card (criterion 11 of the plan, `criteria_draft.page_of`). Every fault refuses the
ask before anything is written. The parts are checked for a fence left open as the criteria are,
since a fence that never closes would cover what comes after it.
"""

from typing import TYPE_CHECKING

from lem.app.asks import stored
from lem.app.criteria import grilled, stopped, texts
from lem.kernel.errors import Refusal
from lem.model.asks import cards_checked, criteria_needs, criteria_text, pictures
from lem.model.criteria import digest, inbox_fences
from lem.model.criteria.read import sheet_of
from lem.model.criteria.unblocked import unblocked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.criteria.where import Here
    from lem.model.asks.criteria_cards import Cards
    from lem.records.task import Task

FIX = (
    "write the cards as Markdown with no ::: line, every code fence closed and each picture "
    "there, then run lem ask put SLUG --criteria --cards FILE again"
)


def text_of(path: Path) -> str:
    """The cards file; refused when it cannot be read."""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise Refusal(
            "cards-file",
            f"the cards file {path} cannot be read: {error}",
            "write the cards to a file, then name it with --cards",
        ) from error


def faults_of(text: str, path: Path) -> None:
    """Refuse the cards `text`, the file `path`, when it holds a line that opens a block of the
    Inbox or a picture that is not there, each named."""
    faults = list(stored.missing(text, path))
    if unblocked(text) != text:
        faults.insert(0, "a line that opens a block of the owner's Inbox (:::)")
    if faults:
        listed = "; ".join(faults)
        raise Refusal("cards-markdown", f"{path} holds {listed}", FIX)


def cards_of(path: Path | None) -> Cards | None:
    """The cards of the file `path`, checked, each local picture named by its absolute path;
    None with no file."""
    if path is None:
        return None
    text = text_of(path)
    faults_of(text, path)
    inbox_fences.checked(text, str(path))
    return cards_checked.checked(moved_of(text, path), str(path))


def moved_of(text: str, path: Path) -> str:
    """The cards `text` of the file `path` with each local picture named by its absolute
    path."""
    found = stored.sources(text, path)
    named = {name: str(source) for name, source in found.items()}
    return pictures.moved(text, named)


def places_of(here: Here, task: Task) -> tuple[str, ...]:
    """The places of the obstacles of the task's grilling while it is of the criteria the page
    shows; none when the criteria changed after it, or with no grilling."""
    found = task.criteria.grilling
    if found is None:
        return ()
    grilled_marks = (found.digest, found.load)
    if grilled.marks_now(task, here.sheet) != grilled_marks:
        return ()
    return criteria_needs.places_of(found)


def checked(here: Here, raw: bytes, path: Path | None) -> Cards | None:
    """Before the ask is written: the criteria `raw` wait for an ask and show each persona's
    rewrite that binds them, and the cards of `path` are checked and, on a page, hold each card
    the read and the grilling of this text need; a line needs none."""
    task = here.read().task
    criteria_text.wait_of(task, digest.shown(raw))
    text = texts.text_of(raw, here.sheet)
    stopped.rewrites_shown(task, text, here.sheet.name)
    cards = cards_of(path)
    if criteria_text.kind_of(sheet_of(text, here.sheet.name).size) == "line":
        return cards
    refusal = criteria_needs.refused(task, cards, places_of(here, task))
    if refusal is not None:
        raise refusal
    return cards
