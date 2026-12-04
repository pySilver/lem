"""The checks before a page an ask opens at the Mac (`lem ask page`;
`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac").

A line opens no page, an ask with nothing that waits has nothing to show, and an ask the owner
closed with no answer opens no page again but on his word (`model/asks/page_open.py`). A task
has at most one page that runs at a time ("How it holds the load"); a page on record with no end
whose program is gone (a `lem ask page` that was killed) holds no other page back.
"""

from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.app.asks.due import page_of
from lem.app.asks.page_stop import runs
from lem.app.tasks import release
from lem.kernel.errors import Refusal
from lem.model.asks import page_open

if TYPE_CHECKING:
    from lem.app.asks.page_where import Where
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask
    from lem.records.task import Task


def none_runs(where: Where, task: Task, plannotator: Plannotator) -> None:
    """Refuse while another page of the task runs."""
    for ask, page in page_open.unended(task):
        running = page_of(where.folder, ask, page.number)
        if running is not None and runs(plannotator, running):
            raise Refusal(
                "page-open",
                f"the page {page.number} of the ask {ask.id} of {where.slug} waits for the "
                "owner at the Mac: a task shows one page at a time",
                "go on in the chat; that page ends when the owner answers or closes it",
            )


def checked(where: Where, ask_id: str, plannotator: Plannotator, *, again: bool) -> Ask:
    """The ask, once it may open a page now; `again` is the owner's word to open it again."""
    record = release.checked(where.state, where.slug)
    ask = taking.found(record, ask_id)
    refused = page_open.refusal(ask, where.slug, again=again)
    if refused is not None:
        raise refused
    none_runs(where, record.task, plannotator)
    return ask
