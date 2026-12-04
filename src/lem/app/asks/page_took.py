"""The end of a page of questions read and written
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from";
criterion 9): the strict reader reads the feedback against
that page's own list of keys (`model/asks/page_read.py`); an answer it cannot read leaves the
whole page unread, its end is written as `unread`, and the command is refused with what Lem
could not read; else the page's end and its answers are written in one write, with what they
owe.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.app.asks.took_out import Took, notes_of
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import page_end, page_read

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import PageEnd
    from lem.model.asks.answering import Applied
    from lem.records.ask_steps import Ended

UNREAD = "ask-unread"
TOLD = (
    "say in the terminal what Lem could not read; the questions wait in the Inbox, and the "
    "owner's words there or in the terminal are taken with lem ask took --typed"
)

type Where = tuple[Path, str]


def ended(where: Where, asked: PageEnd, how: Ended) -> None:
    """Write the end of the page `asked` names, with no answer."""
    state, slug = where
    step = partial(page_end.ending, asked.page, how, clock.now())
    taking.wrote(state, slug, asked.ask, step)


def refused(where: Where, asked: PageEnd, read: page_read.PageRead) -> Refusal:
    """The page's end written as `unread`, and the refusal that says what Lem could not
    read."""
    ended(where, asked, "unread")
    why = "; ".join(read.faults)
    return Refusal(
        UNREAD,
        f"Lem could not read the page {asked.page} of the ask {asked.ask}, and every question "
        f"of it still waits: {why}",
        TOLD,
    )


def answered(read: page_read.PageRead, page: int) -> taking.Step:
    """The step that writes the page's end and its answers."""
    came = ("page", clock.now(), page)
    return partial(page_end.answered_on, read.picks, came)


def took_of(slug: str, done: Applied, read: page_read.PageRead, page: int) -> Took:
    """What the command says of the answers the page recorded."""
    return Took(
        task=slug,
        recorded=done.recorded,
        before=done.before,
        waiting=page_end.waiting(done.ask),
        notes=notes_of(read.notes, page=page),
    )


def questions(where: Where, asked: PageEnd, text: str) -> Took:
    """Read the feedback `text` of a page of questions, and record its end and its answers;
    refused, with its end written as `unread`, when an answer does not read."""
    state, slug = where
    ask = taking.found(release.checked(state, slug), asked.ask)
    read = page_read.read_page(text, page_end.keys_of(ask, asked.page), ask)
    if read.faults:
        raise refused(where, asked, read)
    done = taking.wrote(state, slug, ask.id, answered(read, asked.page))
    return took_of(slug, done, read, asked.page)
