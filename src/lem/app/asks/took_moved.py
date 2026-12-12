"""The decision a page over the session printed just before a move took its questions to the
Inbox (`model/asks/moved_page.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`,
task 2, case b of question 1 of the plan talk).

The page is read against its own list of keys, as any page is (`page_took.py`), and his answers
are written on the moved ask's questions that carry the page's, from the page at the Mac, with
what they owe: their withdrawal in the Inbox, which runs at once. His own words on the page with
no pick are left for the session, as any page leaves them (`page_took.py`), with the line that
takes them on the moved ask's question that carries the page's, and so are his words that ask
for an explainer of the page, as that question's key (`model/asks/explain_asked.py`). A moved
question he answered before, in the Inbox, records nothing again and says the answer on record.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import page_took, stored, taking
from lem.app.asks.took_out import Took, notes_of
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import (
    explain_asked,
    moved_page,
    page_end,
    page_read,
    shown_prompts,
)
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import PageEnd
    from lem.model.asks.answering import Applied
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask


type Where = tuple[Path, str]
# The moved ask that carries the page's questions, the page's end, and its feedback.
type Given = tuple[Ask, PageEnd, str]


def answers(where: Where, asked: PageEnd, text: str) -> page_read.PageRead:
    """The feedback `text` of the page `asked` names, read against its own list of keys;
    refused, with its end written as `unread`, when a fault other than his words leaves the
    whole page unread."""
    state, slug = where
    ask = shown_prompts.as_shown(
        taking.found(release.checked(state, slug), asked.ask),
        partial(stored.text_of, state, slug),
    )
    read = page_read.read_page(text, page_end.keys_of(ask, asked.page), ask)
    if read.unread_whole():
        raise page_took.refused(where, asked, read)
    return read


def written(where: Where, given: Given) -> tuple[Applied, page_read.PageRead]:
    """His answers on the page, written on the questions of the moved ask that carry the
    page's, from the page at the Mac, with what they owe; and the page as read."""
    target, asked, text = given
    read = answers(where, asked, text)
    done = taking.wrote(*where, target.id, step_of(target, asked, read))
    return done, read


def step_of(target: Ask, asked: PageEnd, read: page_read.PageRead) -> taking.Step:
    """The step that writes the answers `read` of the page `asked` names on the questions of
    the moved ask `target` that carry the page's, from the page at the Mac, with his words it
    left for the session kept on those questions (`Question.page_words`)."""
    picks = moved_page.redirected(target, asked.ask, read.picks)
    worded = moved_page.redirected(target, asked.ask, read.worded)
    now = clock.now()
    step = taking.answered(picks, ("page", now, None), ())
    return partial(page_end.words_kept, worded, now, step)


def unread_of(slug: str, given: Given, read: page_read.PageRead) -> tuple[str, ...]:
    """His words on the page that Lem leaves for the session (`read.worded`), each with the
    line of `lem ask took --typed` that takes them on the moved ask's question that carries
    the page's."""
    target, asked, _ = given
    worded = moved_page.redirected(target, asked.ask, read.worded)
    return tuple(one.told(slug, target.id, paged=True) for one in worded)


def explained_of(given: Given, read: page_read.PageRead) -> tuple[str, ...]:
    """Each question of the moved ask that carries the page's, by its key `ASK/N`, whose answer
    on the page asks for an explainer (`model/asks/explain_asked.py`) while it waits."""
    target, asked, _ = given
    requests = moved_page.redirected(target, asked.ask, read.explain)
    return explain_asked.keys_of(target.id, explain_asked.given_on(target, requests))


def took(folder: Path, slug: str, given: Given, plannotator: Plannotator) -> Took:
    """Take the feedback of the page `given` names as his answers to the questions of the
    moved ask that carries the page's, with his words it left for the session, and run what
    they owe."""
    where = (places.workspace(folder).state, slug)
    done, read = written(where, given)
    said = Took(
        task=slug,
        recorded=done.recorded,
        before=done.before,
        waiting=page_end.waiting(done.ask),
        notes=notes_of(read.notes, page=given[1].page),
        unread=unread_of(slug, given, read),
        explain=explained_of(given, read),
    )
    return taking.settled(*where, plannotator, said)
