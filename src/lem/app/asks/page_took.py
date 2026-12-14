"""The end of a page of questions read and written
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from";
criterion 9): the strict reader reads the feedback against
that page's own list of keys (`model/asks/page_read.py`). A page records what it could read
(`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision 6): when each fault is a fault of
his words, the page's end and its answers are written in one write, with what they owe, each
question with his words stays open, and its fault comes back as `unread` with the line of
`lem ask took --typed --from-page` that takes them, his words kept on the question as the proof
of his word (`Question.page_words`). Any other fault leaves the whole page unread: its end is
written as `unread`, and the command is refused with what Lem could not read. His words that ask
for an explainer of the page record no answer, and their question comes back as `explain`
(`model/asks/explain_asked.py`). The page of a version of the mockup (`Ask.mockup`) is read by the
version's rule (`model/asks/mockup_end.py`): his notes with no pick, his words in the answer's box
and a feedback with no part of answers among them, are his answer "Change it".

Each heading is read against the question as the page showed it: the ask's stored file, which
names each local picture by the absolute path of its copy (`stored.py`), where the record keeps
the path the ask's text wrote, which a line in the terminal shows. The prompts are read from that
file as the ask was read, so an ask that waits from a release before reads the same, and no record
changes (`model/asks/shown_prompts.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import stored, taking
from lem.app.asks.took_out import Took, notes_of
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import (
    explain_asked,
    mockup_end,
    page_end,
    page_read,
    shown_prompts,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import PageEnd
    from lem.model.asks.answering import Applied
    from lem.records.ask_steps import Ended, PageAnswer

UNREAD = "ask-unread"
TOLD = (
    "say in the terminal what Lem could not read; the questions still wait, and the owner's "
    "words in the terminal are taken with lem ask took --typed"
)

type Where = tuple[Path, str]


def ended(where: Where, asked: PageEnd, how: Ended) -> None:
    """Write the end of the page `asked` names, with no answer."""
    state, slug = where
    step = partial(page_end.ending, asked.page, how, clock.now())
    taking.wrote(state, slug, asked.ask, step)


def criteria_ended(where: Where, asked: PageEnd, said: PageAnswer) -> None:
    """Write the end of the criteria's page `asked` names as answered, with the answer `said`
    it ended with: the record of his pick and his note that the proof of his word reads
    (`app/owner/word_page.py`)."""
    state, slug = where
    step = partial(page_end.criteria_ending, asked.page, said, clock.now())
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
    """The step that writes the page's end and its answers, with his words it left for the
    session kept on their questions (`Question.page_words`)."""
    now = clock.now()
    came = ("page", now, page)
    step = partial(page_end.answered_on, read.picks, came)
    return partial(page_end.words_kept, read.worded, now, step)


def took_of(slug: str, done: Applied, read: page_read.PageRead, page: int) -> Took:
    """What the command says of the answers the page recorded, of his words it left for the
    session, and of each question whose answer asks for an explainer."""
    ask = done.ask.id
    return Took(
        task=slug,
        recorded=done.recorded,
        before=done.before,
        waiting=page_end.waiting(done.ask),
        notes=notes_of(read.notes, page=page),
        unread=tuple(one.told(slug, ask, paged=True) for one in read.worded),
        explain=explain_asked.keys_of(
            ask, explain_asked.given_on(done.ask, read.explain)
        ),
    )


def questions(where: Where, asked: PageEnd, text: str) -> Took:
    """Read the feedback `text` of a page of questions, and record its end and the answers it
    could read, those of a version of the mockup by the version's rule; refused, with its end
    written as `unread`, when a fault other than his words leaves the whole page unread."""
    state, slug = where
    ask = shown_prompts.as_shown(
        taking.found(release.checked(state, slug), asked.ask),
        partial(stored.text_of, state, slug),
    )
    read = page_read.read_page(text, page_end.keys_of(ask, asked.page), ask)
    if ask.mockup is not None:
        read = mockup_end.on_page(ask.questions[0], read)
    if read.unread_whole():
        raise refused(where, asked, read)
    done = taking.wrote(state, slug, ask.id, answered(read, asked.page))
    return took_of(slug, done, read, asked.page)
