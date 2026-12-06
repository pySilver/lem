"""The owner's word on one task, with its acts around the one write
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1).

First his answers in the Inbox are taken (`alone_acts.py`); then one write of the task's record
(`model/task/alone_word.py`): the word, the stop after the plan, the merge mark, each question
that waits withdrawn and its pick, but a question his own words answer and the criteria's ask
that his note answers, which stay open for the session's take. A stop after that write loses
nothing: the withdrawals are due and run at the next look, and each pick is a decision that names
its ask and its question. Then the withdrawals run, the picks go into the text of the task's pull
request when one is on record (`app/landing/text_now.py`), and the task's live session is woken
when the word was said outside it; "go alone" on a task that waits at its plan with no stop
after it wakes its session, or opens one when none carries it (`alone_wake.py`).

A sweep of "busy" gives the check that its word still holds (`Holds`), which the write reads on
the record it makes: when the word in force changed while his replies were read, the write
changes nothing and takes no pick (`app/owner/busy_task.py`). A word that no longer holds, or
that is not newer than the task's own, writes nothing and wakes no session, but a "go alone" on a
task that waits at its plan with no stop after it, which a fault after an earlier write of the
word can leave with no session: that one wakes or opens it (`alone_wake.unwritten`). A newer
word that leaves the record as it was writes nothing either (`model/task/alone_word.py`), and
wakes the session only when the sweep says so (`wakes`): the sweep of a typed or newer "busy"
does, on a task with no question that waits too; the same "busy" heard again, over a question his
own words answer, does not (`docs/plans/2026-12-05-go-alone-second-review-fixes.md`, task 2).

What the word did to the stop after the plan is read from the record that the write's try read
and the one it wrote, so a word that another write came before is judged on the record it
changed (`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, question 2 of the
talk).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import committed
from lem.app.landing import text_now
from lem.app.tasks import alone_acts, alone_wake
from lem.kernel import clock
from lem.model.asks import alone_picks
from lem.model.task import alone_word
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record

# Whether the word still holds when its write is made.
type Holds = Callable[[], bool]
# The write of a word on the record as it is, and the picks it takes.
type Making = Callable[[Record], alone_word.Making]
# The picks of a word, and what its write did to the stop after the plan; None when it writes
# nothing.
type Taken = tuple[alone_word.Picks | None, alone_word.Stop | None]


class Went(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The word on one task: whether it changed the task, the answers of the owner's it took
    from his Inbox first, the answers it could not read, each with the line of `lem ask took`
    that takes his words, whose question stays open and takes no pick (`unread`), the line of
    his note on the criteria, whose ask stays open and takes no pick, with the command that
    gives his words in each reply that carries it (`criteria`), the questions Lem took for him
    (a pick with no option waits for the session's own guess), each withdrawal that did not run
    and stays due, why the pull request's newer text with the picks waits, when it does, whether
    the task's live session got `lem: SLUG owner`, whether a session was opened for the task
    that waits at its plan (`opened`), why Lem could neither wake nor open one for it, when it
    saw no live session to send the missed wake to again (`stranded`,
    `alone_wake.Roused`), and what the word did to the stop after the plan
    (`model/task/alone_word.py`, `Stop`): his "plan only" worked as "go alone"
    (`plan_taken`), the stop his "go alone, plan only" set is gone (`stop_cleared`), or a stop
    stays (`stop_stays`)."""

    task: str
    changed: bool
    answers: tuple[str, ...] = ()
    unread: tuple[str, ...] = ()
    criteria: str | None = None
    picks: tuple[alone_picks.Pick, ...] = ()
    due: tuple[str, ...] = ()
    text_waits: tuple[str, ...] = ()
    woke: bool = False
    opened: bool = False
    stranded: str | None = None
    plan_taken: bool = False
    stop_cleared: bool = False
    stop_stays: bool = False

    @classmethod
    def unchanged(
        cls, slug: str, replies: alone_acts.Replies, roused: alone_wake.Roused
    ) -> Went:
        """The word on the task `slug` that wrote nothing, with the answers taken before and
        the wake after it (`alone_wake.unwritten`)."""
        return cls(
            task=slug,
            changed=False,
            answers=replies.answers,
            unread=replies.unread,
            criteria=replies.criteria,
            woke=roused.woke,
            opened=roused.opened,
            stranded=roused.stranded,
        )


def while_held(record: Record, *, making: Making, holds: Holds) -> alone_word.Making:
    """The write of the word while it still holds; no write and no pick otherwise."""
    if not holds():
        return None, None
    return making(record)


def wrote(
    record: Record, *, making: Making, word: alone_word.Word
) -> tuple[Callable[[Record], Record] | None, Taken]:
    """The write of `making` on the record as it is, and its picks with what it does to the
    stop after the plan, read from this record and the one it writes; None for no write."""
    change, picks = making(record)
    if change is None:
        return None, (picks, None)
    return change, (picks, word.stopped(record.task, change(record).task))


def held_by(making: Making, holds: Holds | None) -> Making:
    """The write `making`; with `holds`, no write and no pick when the word no longer holds."""
    if holds is None:
        return making
    return partial(while_held, making=making, holds=holds)


def gone(
    reach: Reach,
    slug: str,
    word: alone_word.Word,
    holds: Holds | None = None,
    *,
    wakes: bool = False,
) -> Went:
    """Say the word on the task `slug`: take his answers, write, run the withdrawals, wake.
    With `holds`, the write changes nothing when the word no longer holds. With `wakes`, a
    newer word that leaves the record as it was wakes the task's live session too."""
    replies = alone_acts.before(reach, slug, word)
    now = clock.now()
    saved, (picks, stop) = committed(
        reach.here.where.state,
        slug,
        partial(
            wrote,
            making=held_by(
                partial(alone_word.making, word=word, now=now, held=replies.held),
                holds,
            ),
            word=word,
        ),
    )
    if picks is None or stop is None:
        return Went.unchanged(
            slug,
            replies,
            alone_wake.unwritten(
                reach.here, saved, word, now, wakes=wakes and picks is not None
            ),
        )
    return written(
        reach,
        replies,
        saved,
        (picks, stop),
        partial(alone_wake.roused, reach.here, word=word, now=now),
    )


def written(
    reach: Reach,
    replies: alone_acts.Replies,
    saved: Record,
    taken: tuple[alone_word.Picks, alone_word.Stop],
    rouse: Callable[[Record], alone_wake.Roused],
) -> Went:
    """The acts after a write `saved` that changed the task, in their order: the withdrawals,
    the text of the pull request, and the wake `rouse` (`alone_wake.roused`)."""
    picks, stop = taken
    due_now = alone_acts.ran(reach, saved)
    text_waits = texted(reach, saved.task.slug, picks)
    roused = rouse(saved)
    return Went(
        task=saved.task.slug,
        changed=True,
        answers=replies.answers,
        unread=replies.unread,
        criteria=replies.criteria,
        picks=picks,
        due=due_now,
        text_waits=text_waits,
        woke=roused.woke,
        opened=roused.opened,
        stranded=roused.stranded,
        plan_taken=stop.taken,
        stop_cleared=stop.cleared,
        stop_stays=stop.stays,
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
