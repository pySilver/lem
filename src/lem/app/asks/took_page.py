"""`lem ask took SLUG --ask ID --page N --end FILE`: the end of the page `N` an ask opened, which
`lem ask page` gives when its page ends with a decision
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from").

A page of questions is read by its own list of keys (`page_took.py`); the criteria's page by the
criteria's rule (`criteria_took.py`); a page the owner closed with no answer is written as
`dismissed`, and the ask too, and nothing is recorded.
"""

from typing import TYPE_CHECKING

from lem.app.asks import criteria_took, page_took, taking
from lem.app.asks.took_out import Took
from lem.app.tasks import release
from lem.kernel.errors import Refusal
from lem.model.asks import page_end
from lem.ports.plannotator_pages import Dismissed
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import PageEnd
    from lem.ports.plannotator import Plannotator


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
    if isinstance(end, Dismissed):
        page_took.ended((state, slug), asked, page_end.DISMISSED)
        return Took(task=slug, waiting=page_end.waiting(ask))
    if ask.criteria is not None:
        page_took.ended((state, slug), asked, "answered")
        return criteria_took.from_page(folder, slug, (ask, asked), plannotator)
    said = page_took.questions((state, slug), asked, end.feedback or "")
    return taking.settled(state, slug, plannotator, said)
