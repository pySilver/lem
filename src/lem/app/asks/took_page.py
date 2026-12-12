"""The end of the page `N` an ask opened, which `lem ask page` reads in Lem's own process when
its page ends with a decision (`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer,
wherever it comes from"); `lem ask took --page N --end FILE`, an end from a file the caller
names, is refused (`cli/ask/took.py`).

A page of questions is read by its own list of keys (`page_took.py`); the criteria's page by the
criteria's rule (`criteria_took.py`), with his pick and his note kept on the page in the write of
its end (`Page.said`), the proof of his word for the session's command that takes them; a page
the owner closed with no answer is written as `dismissed`, and the ask too, and nothing is
recorded. A page that Lem stopped when a move took its questions to the Inbox, and that printed
his decision just before, is read as his answers to the moved ask's questions that carry its own
(`took_moved.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import criteria_took, page_took, taking, took_moved
from lem.app.asks.took_out import Took
from lem.app.tasks import release
from lem.kernel.errors import Refusal
from lem.model.asks import moved_page, page_end
from lem.ports.plannotator_pages import Dismissed
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import PageEnd
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask


def moved_away(folder: Path, slug: str, asked: PageEnd) -> Ask | None:
    """The moved ask whose receipt took the questions of the page `asked` names, when the page
    printed his decision and asks no criteria; None otherwise."""
    record = release.checked(places.workspace(folder).state, slug)
    ask = taking.found(record, asked.ask)
    if isinstance(asked.end, Dismissed) or ask.criteria is not None:
        return None
    return moved_page.took_page(record.task, ask, asked.page)


def took(folder: Path, slug: str, asked: PageEnd, plannotator: Plannotator) -> Took:
    """Read the end of the page an ask opened, which `asked` names with its end."""
    state = places.workspace(folder).state
    ask = taking.found(release.checked(state, slug), asked.ask)
    if page_end.page_of(ask, asked.page) is None:
        raise Refusal(
            "no-page",
            f"the ask {ask.id} opened no page {asked.page}",
            f"lem ask show {slug} lists its asks; lem ask page opens a page",
        )
    end = asked.end
    target = moved_away(folder, slug, asked)
    if target is not None and not isinstance(end, Dismissed):
        return took_moved.took(
            folder, slug, (target, asked, end.feedback or ""), plannotator
        )
    if isinstance(end, Dismissed):
        page_took.ended((state, slug), asked, page_end.DISMISSED)
        return Took(task=slug, waiting=page_end.waiting(ask))
    if ask.criteria is not None:
        return criteria_took.from_page(folder, slug, (ask, asked), plannotator)
    said = page_took.questions((state, slug), asked, end.feedback or "")
    return taking.settled(state, slug, plannotator, said)
