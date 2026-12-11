"""The end of a page an ask opened at the Mac, written into the ask
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac"): `answered` when its
answers were read, `unread` when Lem could not read them, and `dismissed` when the owner closed it
with no answer, which marks the ask too; and the answers a page carried, written with its end in
one write: on the ask's questions for a page of questions, and on the page itself (`Page.said`)
for the criteria's page, whose ask keeps no answer of its own. His own words that a page of
questions leaves for the session are kept on their question in the same write
(`Question.page_words`), the proof of his word for the session's take of them.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answer_owes, answering
from lem.records.ask_steps import PageWords

if TYPE_CHECKING:
    from lem.model.asks.picked import Pick
    from lem.model.asks.unread import Unread
    from lem.records.ask_steps import Ended, Page, PageAnswer
    from lem.records.asks import Ask
    from lem.records.base import Moment

DISMISSED = "dismissed"


def page_of(ask: Ask, number: int) -> Page | None:
    """The page `number` the ask opened, or None."""
    pages = {page.number: page for page in ask.pages}
    return pages.get(number)


def keys_of(ask: Ask, number: int) -> tuple[str, ...]:
    """The keys of the questions the page `number` shows, in their order; none for a page the
    ask did not open."""
    page = page_of(ask, number)
    return page.keys if page else ()


def page_ended(page: Page, how: Ended, now: Moment, said: PageAnswer | None) -> Page:
    """`page` ended `how` at `now`, with the answer `said`, or the one it kept before when
    `said` is None."""
    kept = page.said if said is None else said
    return replace(page, ended=how, ended_at=now, said=kept)


def ended(
    ask: Ask, number: int, how: Ended, now: Moment, said: PageAnswer | None = None
) -> Ask:
    """`ask` with the end of its page `number`, with the answer `said` of a criteria's page
    (one it kept before stays when `said` is None), and its dismissal when the owner closed
    it."""
    pages = tuple(
        page_ended(one, how, now, said) if one.number == number else one
        for one in ask.pages
    )
    dismissed = now if how == DISMISSED else ask.dismissed
    return replace(ask, pages=pages, dismissed=dismissed)


def ending(number: int, how: Ended, now: Moment, ask: Ask) -> answering.Applied:
    """The step that writes the end of the page `number`, with no answer."""
    return answering.Applied(ask=ended(ask, number, how, now))


def criteria_ending(
    number: int, said: PageAnswer, now: Moment, ask: Ask
) -> answering.Applied:
    """The step that writes the end of the criteria's page `number` as answered, with the
    answer `said` it ended with and no answer on the ask's question, which the criteria's ask
    keeps none of."""
    return answering.Applied(ask=ended(ask, number, "answered", now, said))


def answered_on(
    picks: tuple[Pick, ...], came: answering.Came, ask: Ask
) -> answering.Applied:
    """The step that writes the end of the page `came` names as answered, and `picks`, its
    answers, with what they owe."""
    _, now, number = came
    shown = ended(ask, number or 0, "answered", now)
    return answer_owes.owes(answering.applied(shown, picks, came), came, ())


def worded_on(ask: Ask, worded: tuple[Unread, ...], now: Moment) -> Ask:
    """`ask` with his own words of `worded`, which a page read at `now` left for the session,
    kept on the question each answers."""
    kept = {one.number: one.words for one in worded if one.words is not None}
    questions = tuple(
        replace(one, page_words=PageWords(words=kept[one.number], at=now))
        if one.number in kept
        else one
        for one in ask.questions
    )
    return replace(ask, questions=questions)


def words_kept(
    worded: tuple[Unread, ...],
    now: Moment,
    step: answering.Step,
    ask: Ask,
) -> answering.Applied:
    """The step `step` on `ask` with his words of `worded` kept on their questions first."""
    return step(worded_on(ask, worded, now))


def waiting(ask: Ask) -> tuple[str, ...]:
    """The key `ASK/N` of each question of the ask that still waits."""
    return tuple(
        answering.key_of(ask, one)
        for one in ask.questions
        if one.state == answering.OPEN
    )
