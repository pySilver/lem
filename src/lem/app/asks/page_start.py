"""The checks before a page an ask opens at the Mac (`lem ask page`;
`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac").

An ask whose place is the Inbox opens no page: its question waits in the owner's Inbox alone,
and he may type his answer in the session (`docs/plans/2026-12-05-one-question-one-place.md`,
criterion 3). A line opens no page, an ask with nothing that waits has nothing to show, and an
ask the owner closed with no answer opens no page again but on his word
(`model/asks/page_open.py`). A task has at most one page that runs at a time ("How it holds the
load"); a page on record with no end whose program is gone (a `lem ask page` that was killed)
holds no other page back. An ask whose explainer page is gone from the task's folder opens no page
(`model/asks/explaining.py`); one that names none, as each ask of Lem 0.4.26, opens as before.
"""

from typing import TYPE_CHECKING

from lem.app.asks import explainer_checks, taking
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


def in_inbox(ask: Ask, slug: str) -> None:
    """Refuse the page of an ask whose place is the Inbox."""
    if ask.place != "inbox":
        return
    link = ask.receipt.url if ask.receipt else f"the thread {ask.thread}"
    raise Refusal(
        "ask-in-inbox",
        f"the ask {ask.id} of {slug} waits in the owner's Inbox ({link}), its one place, and "
        "opens no page at the Mac",
        "say its one line in the session: the owner answers in the Inbox, or types his "
        f"answer in the session, which lem ask took {slug} --typed WORDS --question "
        f"{ask.id}/N records",
    )


def checked(where: Where, ask_id: str, plannotator: Plannotator, *, again: bool) -> Ask:
    """The ask, once it may open a page now; `again` is the owner's word to open it again."""
    record = release.checked(where.state, where.slug)
    ask = taking.found(record, ask_id)
    in_inbox(ask, where.slug)
    explainer_checks.opens(where.folder, where.slug, ask)
    refused = page_open.refusal(ask, where.slug, again=again)
    if refused is not None:
        raise refused
    none_runs(where, record.task, plannotator)
    return ask
