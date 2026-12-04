"""Whether an ask may open a page at the Mac, and the page it opened written into the ask
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The kind: a page or a line" and "The page
at the Mac"; criterion 6).

A line is said in the terminal, never shown as a page. An ask whose questions no longer wait has
nothing to show. An ask the owner closed with no answer (`dismissed`) opens no page again unless
he asks for it, which the session says with `--again`; that page clears the mark, so the pages
after it, for the questions he left, open as before.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import answering
from lem.records.ask_steps import Page

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.base import Moment, TaskPath
    from lem.records.task import Task

# A page's run: its file in the task's folder, its address and its process.
type Ran = tuple[TaskPath, str, int]


def waiting(ask: Ask) -> frozenset[int]:
    """The numbers of the ask's questions that still wait."""
    return frozenset(one.number for one in ask.questions if one.state == answering.OPEN)


def refusal(ask: Ask, slug: str, *, again: bool) -> Refusal | None:
    """Why the ask opens no page now, or None when it may."""
    if ask.kind == "line":
        return Refusal(
            "ask-line",
            f"the ask {ask.id} is a line: it is said in the terminal with the thread's link, "
            "and opens no page",
            "say its question in the terminal; the owner answers there or in the Inbox",
        )
    if not waiting(ask):
        return Refusal(
            "ask-answered",
            f"no question of the ask {ask.id} waits for the owner: it has nothing to show",
            f"lem ask show {slug} lists what still waits",
        )
    if ask.dismissed is not None and not again:
        return Refusal(
            "ask-dismissed",
            f"the owner closed a page of the ask {ask.id} with no answer, so Lem opens no "
            "page of it again by itself; its questions still wait in the Inbox",
            f"go on in the chat; when the owner asks for the page, lem ask page {slug} "
            f"{ask.id} --again",
        )
    return None


def unended(task: Task) -> tuple[tuple[Ask, Page], ...]:
    """Each page of the task's asks with no end on record, with its ask."""
    return tuple(
        (ask, page) for ask in task.asks for page in ask.pages if page.ended is None
    )


def made(ask: Ask, ran: Ran, now: Moment) -> Page:
    """The page the ask opens now: its number, the keys of the questions that wait, in their
    order (each a question's number in the ask, as text), and its run: its file in the task's
    folder, its address and its process."""
    path, address, pid = ran
    number = 1 + max((page.number for page in ask.pages), default=0)
    keys = tuple(str(one) for one in sorted(waiting(ask)))
    return Page(
        number=number, keys=keys, pid=pid, address=address, path=path, opened=now
    )


def recorded(page: Page, asked: tuple[str, bool], ask: Ask) -> answering.Applied:
    """`ask` with the page it opened, checked again on the ask as it is, and no mark of a
    close with no answer: the page is open now, on its own or on the owner's word; `asked` is
    the task's slug and that word."""
    slug, again = asked
    refused = refusal(ask, slug, again=again)
    if refused is not None:
        raise refused
    shown = replace(ask, pages=(*ask.pages, page), dismissed=None)
    return answering.Applied(ask=shown)
