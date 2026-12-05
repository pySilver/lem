"""The owner's word on one task, with its acts around the one write
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1).

First his answers in the Inbox are taken (`alone_acts.py`); then one write of the task's record
(`model/task/alone_word.py`): the word, the merge mark, each question that waits withdrawn and
its pick, but a question his own words answer, which stays open for the session's take. A stop
after that write loses nothing: the withdrawals are due and run at the next look, and each pick is
a decision that names its ask and its question. Then the withdrawals run, the picks go into the
text of the task's pull request when one is on record (`app/landing/text_now.py`), and the task's
live session is woken when the word was said outside it.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import committed
from lem.app.landing import text_now
from lem.app.tasks import alone_acts
from lem.kernel import clock
from lem.model.asks import alone_picks
from lem.model.task import alone_word
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach


class Went(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The word on one task: whether it changed the task, the answers of the owner's it took
    from his Inbox first, the answers it could not read, each with the line of `lem ask took`
    that takes his words, whose question stays open and takes no pick (`unread`), the questions
    Lem took for him (a pick with no option waits for the session's own guess), each withdrawal
    that did not run and stays due, why the pull request's newer text with the picks waits, when
    it does, and whether the task's live session got `lem: SLUG owner`."""

    task: str
    changed: bool
    answers: tuple[str, ...] = ()
    unread: tuple[str, ...] = ()
    picks: tuple[alone_picks.Pick, ...] = ()
    due: tuple[str, ...] = ()
    text_waits: tuple[str, ...] = ()
    woke: bool = False


def gone(reach: Reach, slug: str, word: alone_word.Word) -> Went:
    """Say the word on the task `slug`: take his answers, write, run the withdrawals, wake."""
    replies = alone_acts.before(reach, slug, word)
    now = clock.now()
    making = partial(alone_word.making, word=word, now=now, held=replies.held)
    saved, picks = committed(reach.here.where.state, slug, making)
    if picks is None:
        return Went(
            task=slug, changed=False, answers=replies.answers, unread=replies.unread
        )
    return Went(
        task=slug,
        changed=True,
        answers=replies.answers,
        unread=replies.unread,
        picks=picks,
        due=alone_acts.ran(reach, saved),
        text_waits=texted(reach, slug, picks),
        woke=alone_acts.woken(reach.here, slug, now),
    )


def texted(
    reach: Reach, slug: str, picks: tuple[alone_picks.Pick, ...]
) -> tuple[str, ...]:
    """Edit the picks into the text of the task's pull request, when the word took one and a
    pull request is on record: why its newer text waits, when the edit failed."""
    decided = [one for one in picks if one.decision is not None]
    if not decided:
        return ()
    here = reach.here
    return text_now.edited(here.where, slug, here.ports)
