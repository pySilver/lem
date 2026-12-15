"""`lem ask page SLUG ID [--again]`: the ask's questions that still wait, on one `plannotator
annotate` page over the task's session at the Mac, and the page's end read as the owner's answer
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac"; criteria 3, 6, 8 and
12).

The session runs it in the background: it checks the ask (`page_start.py`), opens the page
(`page_made.py`), shows it with no focus taken and marks the session as waiting
(`page_shown.py`), and waits for its end (`page_wait.py`). Plannotator's own end, or his answer on
disk when he closed the overlay after it, is read as `lem ask took --page N` reads it
(`took_page.py`); his close with no answer marks the ask `dismissed`, and no page of it opens
again until he asks for it (`--again`). Lem's stop reads nothing, and the command reports its
cause (`model/asks/page_cause.py`): `answered` after his answer typed in the terminal (or, for an
ask of Lem 0.4.23, sent from the Inbox), `withdrawn` after any other close
(`docs/plans/2026-12-05-one-question-one-place.md`, task 2). A stop of a move of its questions to
the Inbox while he was away from the Mac is `withdrawn` too, and the line the session says is the
move's, with the thread's link (`model/asks/moved_line.py`). Whatever ended it, the page's file
goes, its overlay closes, and its program stops.

A talk's page (`Ask.at_mac`) is the task's Inbox thread alone over the session, with no program of
its own (`thread_page.py`, `docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`, task 2):
it ends when its end is on record, which comes once no question of the ask waits, and reports its
cause the same way; his close of the overlay marks the ask `dismissed` as above, and its questions
still wait in the thread. A load that fails ends the page as Lem's stop and is refused with one
line, its why and the thread's link (`thread_wait.py`).
"""

from contextlib import ExitStack
from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import (
    page_made,
    page_shown,
    page_start,
    page_wait,
    taking,
    thread_page,
    thread_wait,
    took_page,
)
from lem.app.asks.page_stop import stop_running
from lem.app.asks.page_where import where_of
from lem.app.asks.took_out import PageEnd, Took
from lem.kernel import clock
from lem.model.asks import moved_line, moved_page, page_cause, page_end
from lem.ports.plannotator_pages import Dismissed
from lem.records.base import Frozen
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from lem.app.asks.page_where import Started, Where
    from lem.records.asks import Ask
    from lem.records.task import Task

CLOSED = (
    "The owner closed the page with no answer. Go on in the chat: its questions still wait, "
    "and no page opens again until he asks for it (then {again})."
)
# What the session says when the owner closed a thread's page with no answer.
THREAD_CLOSED = (
    "The owner closed the page with no answer. Its questions still wait in the thread ({link}), "
    "where he answers, or he types his answer here; no page opens again until he asks for it "
    "(then {again})."
)
# What it says when he closed the thread's page of a version of the mockup, which he answers only
# on its card there (`model/asks/mockup_end.py`).
VERSION_CLOSED = (
    "The owner closed the page with no answer. The version still waits on its card in the "
    "thread ({link}), where he answers it; no page opens again until he asks for it "
    "(then {again})."
)
ON_PAGE = "The owner answered on the page."
# What the session says when Lem closed the page, by its cause.
BY_LEM = (
    (
        "answered",
        "The owner answered in the terminal (or the Inbox), and Lem closed the page.",
    ),
    ("withdrawn", "Lem withdrew the questions, and closed the page."),
)


class Paged(Frozen, frozen=True, kw_only=True):
    """What `lem ask page` says: the task, the ask and its page, the page's address, how it
    ended (Lem's stop by its cause), what `took` said of its answers, why agterm's tree could
    not be read when it could not, and the line the session says in the terminal."""

    task: str
    ask: str
    page: int
    address: str
    ended: page_cause.Report
    took: Took | None = None
    unseen: str | None = None
    say: str


def by_lem(where: Where, started: Started) -> tuple[page_cause.Report, None, str]:
    """Lem's stop of the page, by its cause on record, and the line the session says: of a
    move of its questions to the Inbox, the move's line with the thread's link."""
    record = tasks.read(where.state, where.slug)
    ask = taking.found(record, started.ask)
    cause = page_cause.cause_of(ask, started.page.number)
    said = moved_said(record.task, ask, started)
    return cause, None, said or dict(BY_LEM)[cause]


def moved_said(task: Task, ask: Ask, started: Started) -> str | None:
    """The line of the move that took the questions of the page `started` names to the Inbox,
    or None when no move took them."""
    moved = moved_page.took_page(task, ask, started.page.number)
    return None if moved is None else moved_line.line_of(moved)


def read_end(
    where: Where, started: Started, waited: page_wait.Waited, mac: Mac
) -> tuple[page_cause.Report, Took | None, str]:
    """The page's end read and written, and the line the session says: his decision through
    `took`, his close with no answer as `dismissed`, Lem's stop by its cause on record."""
    end = Dismissed() if waited.how == "closed" else waited.end
    if end is None:
        return by_lem(where, started)
    asked = PageEnd(ask=started.ask, page=started.page.number, end=end)
    took = took_page.took(where.folder, where.slug, asked, mac.plannotator)
    if isinstance(end, Dismissed):
        again = f"lem ask page {where.slug} {started.ask} --again"
        return page_end.DISMISSED, took, CLOSED.format(again=again)
    return "answered", took, ON_PAGE


def paged(where: Where, started: Started, waited: page_wait.Waited, mac: Mac) -> Paged:
    """What the command says of the page's end."""
    how, took, say = read_end(where, started, waited, mac)
    return Paged(
        task=where.slug,
        ask=started.ask,
        page=started.page.number,
        address=started.running.url,
        ended=how,
        took=took,
        unseen=waited.unseen,
        say=say,
    )


def shown_until_end(where: Where, started: Started, mac: Mac) -> Paged:
    """Show the page, wait for its end and read it; take it down whatever ended it."""
    with ExitStack() as stack:
        stack.callback(stop_running, started, mac.plannotator)
        shown = page_shown.shown(where, started, mac)
        stack.callback(page_shown.taken_down, shown, mac)
        page_shown.marked(shown, started, mac)
        waited = page_wait.waited(where, started, shown, mac)
        return paged(where, started, waited, mac)


def thread_said(
    where: Where, thread: thread_page.Thread, waited: thread_wait.Waited
) -> tuple[page_cause.Report, str]:
    """The thread's page's end written, and the line the session says: Lem's end by its cause
    on record, his close as `dismissed`, with the card alone for a version of the mockup; a load
    that failed is written as Lem's stop, and refused with the line of `thread_page.not_shown`."""
    if waited.how == "stopped":
        ask = taking.found(tasks.read(where.state, where.slug), thread.ask)
        cause = page_cause.cause_of(ask, thread.page.number)
        return cause, dict(BY_LEM)[cause]
    if waited.how == "failed":
        thread_page.stopped(where, thread)
        raise thread_page.not_shown(where.slug, thread.asked(), waited.why or "")
    step = partial(page_end.ending, thread.page.number, page_end.DISMISSED, clock.now())
    taking.wrote(where.state, where.slug, thread.ask, step)
    again = f"lem ask page {where.slug} {thread.ask} --again"
    closed = VERSION_CLOSED if thread.version else THREAD_CLOSED
    return page_end.DISMISSED, closed.format(link=thread.link, again=again)


def thread_paged(
    where: Where, thread: thread_page.Thread, waited: thread_wait.Waited
) -> Paged:
    """What the command says of the thread's page's end."""
    how, say = thread_said(where, thread, waited)
    return Paged(
        task=where.slug,
        ask=thread.ask,
        page=thread.page.number,
        address=thread.address,
        ended=how,
        unseen=waited.unseen,
        say=say,
    )


def thread_until_end(where: Where, ask: Ask, mac: Mac, *, again: bool) -> Paged:
    """Show the ask's Inbox thread alone over the session, wait for its end and say it; take
    it down whatever ended it."""
    thread = thread_page.started(where, ask, mac, again=again)
    with ExitStack() as stack:
        shown = thread_page.shown(where, thread, mac)
        stack.callback(page_shown.taken_down, shown, mac)
        thread_page.marked(shown, thread, mac)
        return thread_paged(
            where, thread, thread_wait.waited(where, thread, shown, mac)
        )


def page(folder: Path, slug: str, asked: tuple[str, bool], mac: Mac) -> Paged:
    """Show the ask `asked` names, with the owner's word to open it again, at the Mac, and read
    its end."""
    ask_id, again = asked
    where = where_of(folder, slug)
    ask = page_start.checked(where, ask_id, mac.plannotator, again=again)
    if ask.at_mac:
        return thread_until_end(where, ask, mac, again=again)
    flags = (again, mac.terminal.presented(mac.session))
    return shown_until_end(
        where, page_made.started(where, ask, mac.plannotator, flags), mac
    )
