"""The checks before a page an ask opens at the Mac (`lem ask page`). A line opens no page, nor
does a question in the Inbox, one a move took there included; a talk's page (`Ask.at_mac`) shows
its Inbox thread alone. A page opens only while a question waits, and after a close with no
answer only on the owner's word (`model/asks/page_open.py`).

A task has one live page at a time, and a page counts as live by its program, not by a stale
record: `lem ask page` for a thread, Plannotator for an annotate page. A named explainer that is
gone, or a mockup that `mockup_checks.py` refuses, is refused before the owner sees it.
"""

from typing import TYPE_CHECKING

from lem.app.asks import explainer_checks, mockup_checks, taking
from lem.app.asks.due import page_of
from lem.app.asks.page_stop import runs
from lem.app.tasks import release
from lem.hooks import page_mark
from lem.kernel.errors import Refusal
from lem.model.asks import mockup_end, moved_line, page_open

if TYPE_CHECKING:
    from lem.app.asks.page_where import Where
    from lem.ports.plannotator import Plannotator
    from lem.records.ask_steps import Page
    from lem.records.asks import Ask
    from lem.records.task import Task


def shows(where: Where, asked: tuple[Ask, Page], plannotator: Plannotator) -> bool:
    """Whether the page of an ask (`asked`) still runs: a thread's page while its `lem ask
    page` runs, an annotate page while its program runs with no decision."""
    ask, page = asked
    if ask.at_mac:
        return page_mark.alive(page.pid)
    running = page_of(where.folder, ask, page.number)
    return running is not None and runs(plannotator, running)


def none_runs(where: Where, task: Task, plannotator: Plannotator) -> None:
    """Refuse while another page of the task runs."""
    for ask, page in page_open.unended(task):
        if shows(where, (ask, page), plannotator):
            raise Refusal(
                "page-open",
                f"the page {page.number} of the ask {ask.id} of {where.slug} waits for the "
                "owner at the Mac: a task shows one page at a time",
                "go on in the chat; that page ends when the owner answers or closes it",
            )


def moved_away(task: Task, ask: Ask) -> None:
    """Refuse the page of an ask whose questions a move took to the Inbox, or of the moved ask
    itself, with the line the session says of the move: nothing moves back."""
    moved = moved_line.moved_of(task, ask)
    if moved is None or moved.receipt is None:
        return
    link = moved.receipt.url
    line = moved_line.LINE.format(link)
    raise Refusal(
        "ask-in-inbox",
        f"the questions of the ask {ask.id} of {task.slug} moved to the owner's Inbox while he "
        f"was away from the Mac ({link}), their one place, and open no page at "
        "the Mac: nothing moves back",
        f"say the line once, if this session did not say it yet: {line} The owner answers in "
        f"the Inbox, or types his answer here, which lem ask took {task.slug} --typed WORDS "
        f"--question {moved.id}/N records",
    )


def in_inbox(ask: Ask, slug: str) -> None:
    """Refuse the page of an ask whose place is the Inbox, but a talk's page; for a version of
    the mockup, the line names its card alone."""
    if ask.place != "inbox" or ask.at_mac:
        return
    link = ask.receipt.url if ask.receipt else f"the thread {ask.thread}"
    said = (
        "the owner answers only on the version's card in the Inbox"
        if mockup_end.is_version(ask)
        else "the owner answers in the Inbox, or types his answer in the session, which lem "
        f"ask took {slug} --typed WORDS --question {ask.id}/N records"
    )
    raise Refusal(
        "ask-in-inbox",
        f"the ask {ask.id} of {slug} waits in the owner's Inbox ({link}), its one place, and "
        "opens no page at the Mac",
        f"say its one line in the session: {said}",
    )


def version_shown(where: Where, ask: Ask) -> None:
    """Refuse the page of the criteria's `ask` whose version of the mockup the one check of a
    version refuses now; an ask that shows none, as each of the release before, opens as it
    did."""
    if ask.criteria is None or ask.mockup is None:
        return
    fault = mockup_checks.fault_of(where.folder, ask.mockup)
    if fault is None:
        return
    code, why = fault
    raise Refusal(
        code,
        f"the version {ask.mockup!r} that the ask {ask.id} of {where.slug} shows {why}, so "
        "its page does not open",
        f'run lem ask close {where.slug} {ask.id} --why "asked again", then '
        + mockup_checks.FIX,
    )


def checked(where: Where, ask_id: str, plannotator: Plannotator, *, again: bool) -> Ask:
    """The ask, once it may open a page now; `again` is the owner's word to open it again."""
    record = release.checked(where.state, where.slug)
    ask = taking.found(record, ask_id)
    moved_away(record.task, ask)
    in_inbox(ask, where.slug)
    explainer_checks.opens(where.folder, where.slug, ask)
    version_shown(where, ask)
    refused = page_open.refusal(ask, where.slug, again=again)
    if refused is not None:
        raise refused
    none_runs(where, record.task, plannotator)
    return ask
