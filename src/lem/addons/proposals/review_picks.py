"""Save each sent answer once by `MESSAGE/KEY`, since a reply may answer questions of several
reviews.

Read each thread with open, unanswered keys once outside the lock. Under the lock read
`review/sent.json` again, first finish picks waiting for checkouts that read again
(`review_waits.py`), even on closed reviews, then write each Keep or Drop in its question's
place (`review_writes.py`). The same pick can finish an interrupted write. Save why any other
answer was not taken. A scan pick for an unavailable checkout waits on record without another
Inbox read.

Save the answers and close only reviews already replaced or withdrawn when the read began in one
write. This was their last chance for an answer. Keep the current review open.
"""

from typing import TYPE_CHECKING, Final

from lem.addons.proposals import (
    noting,
    review_findings,
    review_saved,
    review_sent,
    review_waits,
)
from lem.addons.proposals.review_writes import NOWHERE, Here, each_written, folder_of
from lem.app.asks import inbox_read
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.base import Day, Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.ports.plannotator_threads import ThreadMessage, ThreadQuestion

# The states of a review whose questions the Inbox takes no answer to anymore.
REVIEW_ENDED: Final = frozenset(("replaced", "withdrawn"))


class Took(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A pick this read saved as taken: its finding, and its checkout in the scan's review, Keep
    or Drop, the number of its review, the item path of a Keep, and his note on it."""

    finding: str
    checkout: str | None = None
    pick: review_saved.Picked
    review: int
    item_path: str | None = None
    note: str | None = None


class NotTaken(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """An answer this read saved as not taken: its finding, and its checkout in the scan's
    review, the number of its review, and why, with his words when the answer was his words;
    his note on it; and whether it waits for its checkout, which a later read writes it into
    once that checkout reads (`review_waits.py`)."""

    finding: str
    checkout: str | None = None
    review: int
    why: str
    note: str | None = None
    waits: bool = False


class Taken(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What one read saved: each pick taken, each answer not taken, and the number of each
    review it closed."""

    picks: tuple[Took, ...] = ()
    not_taken: tuple[NotTaken, ...] = ()
    closed: tuple[int, ...] = ()


class Answered(Frozen, frozen=True, kw_only=True):
    """The Inbox's record of his answer to one question of a review: the review's number and
    day, the finding its question asks, and its checkout in the scan's review, its message and
    key, his answer, and the reply that sent it."""

    review: int
    day: Day
    finding: str
    checkout: str | None = None
    message: str
    key: str
    answer: ThreadAnswer
    reply: str | None = None

    @property
    def pick(self) -> str:
        """The question's `MESSAGE/KEY`, which binds the pick."""
        return f"{self.message}/{self.key}"


def taken(
    threads: noting.Threads, state: Path, today: dt.date, here: Here = NOWHERE
) -> Taken:
    """Save each pick the owner sent on a question of a review of the place whose folder is
    `state` (a repository's state folder, or Lem's home folder) and no read saved yet, on
    `today`, and write each answer that waits for a checkout that reads now, the machine's list
    being `here` (none in a repository's review, whose questions name no checkout); then close
    each review the Inbox ended before the read began: what it saved and closed."""
    entries = review_sent.read(state)
    ended = tuple(
        one.number
        for one in entries.entries
        if one.kind == review_sent.REVIEW
        and not one.closed
        and one.state in REVIEW_ENDED
    )
    reviews = waiting(entries.entries)
    if not reviews and not ended and not review_waits.ready(entries, here):
        return Taken()
    answered = answers_of(threads, reviews)
    with reviewer_items.held(state):
        return saved(state, answered, ended, today, here)


def reads(state: Path) -> bool:
    """Whether a read of the owner's picks of the state folder `state` reads the Inbox now: a
    review that is not closed holds a question with a key and no saved answer. A caller that
    has no Inbox that runs calls `taken` only when it does not."""
    return bool(waiting(review_sent.read(state).entries))


def waiting(entries: tuple[review_sent.Entry, ...]) -> tuple[review_sent.Entry, ...]:
    """Each review of `entries` that no read closed, that the Inbox took, and that holds a
    question with a key and no saved answer."""
    went = (
        one
        for one in entries
        if one.kind == review_sent.REVIEW
        and not one.closed
        and one.message
        and one.thread
    )
    return tuple(
        one
        for one in went
        if any(asked.key and asked.pick is None for asked in one.findings)
    )


def answers_of(
    threads: noting.Threads, reviews: tuple[review_sent.Entry, ...]
) -> tuple[Answered, ...]:
    """His answer to each question of `reviews` that holds no saved answer, as the Inbox holds
    it now: each thread of them read once."""
    ids = dict.fromkeys(one.thread for one in reviews if one.thread)
    shown = {
        message.id: message
        for thread_id in ids
        for message in threads.thread(thread_id).messages
    }
    return tuple(
        found
        for entry in reviews
        for found in answered_of(entry, shown.get(entry.message or ""))
    )


def answered_of(
    entry: review_sent.Entry, message: ThreadMessage | None
) -> tuple[Answered, ...]:
    """His answer to each question of the review `entry` that holds no saved answer, in the
    Inbox's record of its message `message`; none when the thread holds no such message."""
    if message is None:
        return ()
    keyed = {one.key: one for one in message.questions}
    found = (answered_one(entry, asked, keyed) for asked in entry.findings)
    return tuple(one for one in found if one is not None)


def answered_one(
    entry: review_sent.Entry,
    asked: review_sent.Asking,
    keyed: dict[str, ThreadQuestion],
) -> Answered | None:
    """His answer to the question `asked` of the review `entry`, when he sent one and no read
    saved it; `keyed` is each question block of its message by its key."""
    question = keyed.get(asked.key or "")
    if asked.pick is not None or question is None:
        return None
    if question.state != inbox_read.SENT or question.answer is None:
        return None
    return Answered(
        review=entry.number,
        day=entry.day,
        finding=asked.finding,
        checkout=asked.checkout,
        message=entry.message or "",
        key=question.key,
        answer=question.answer,
        reply=question.sent_reply_id,
    )


def saved(
    state: Path,
    answered: tuple[Answered, ...],
    ended: tuple[int, ...],
    today: dt.date,
    here: Here,
) -> Taken:
    """Under the lock of the folder `state`: write each answer that waits for a checkout of
    `here` that reads now, and each answer of `answered` whose question holds no saved answer
    in `sent.json` now, save each there, close each review of `ended` no read closed, and give
    what it saved and closed."""
    entries = review_sent.read(state)
    later = review_waits.saves_of(state, entries, today, here)
    fresh = tuple(one for one in answered if review_saved.unsaved(entries, one))
    saves = (*later, *each_written(state, fresh, today, here))
    shut = review_saved.open_of(entries, ended)
    if saves or shut:
        review_sent.write(state, review_saved.moved(entries, saves, shut))
    return result_of(state, saves, shut)


def result_of(
    state: Path,
    saves: review_saved.Saves,
    shut: tuple[int, ...],
) -> Taken:
    """What the read saved, `saves`, and closed, `shut`, with the item path of each Keep as
    `findings.json` of the state folder it went into holds it."""
    every = tuple(outcome_of(state, pair) for pair in saves)
    return Taken(
        picks=tuple(one for one in every if isinstance(one, Took)),
        not_taken=tuple(one for one in every if isinstance(one, NotTaken)),
        closed=shut,
    )


def outcome_of(
    state: Path,
    pair: tuple[review_saved.Question, review_saved.Saved],
) -> Took | NotTaken:
    """The answer of `pair` to a question of the review of `state` as the read saved it: a
    pick taken, with the item path of a Keep as `findings.json` of the state folder it went
    into holds it, or an answer not taken, with why and whether it waits for its checkout."""
    one, pick = pair
    if not pick.taken or pick.pick is None:
        why = pick.why or "the owner's answer was not taken"
        return NotTaken(
            finding=one.finding,
            checkout=one.checkout,
            review=one.review,
            why=why,
            note=pick.note,
            waits=pick.waits,
        )
    path = item_of(state, one) if pick.pick == "keep" else None
    return Took(
        finding=one.finding,
        checkout=one.checkout,
        pick=pick.pick,
        review=one.review,
        item_path=path,
        note=pick.note,
    )


def item_of(state: Path, one: review_saved.Question) -> str | None:
    """The item path of the finding of `one`, kept, as `findings.json` of the state folder its
    question names holds it."""
    there = folder_of(state, one.checkout)
    kept = review_findings.read(there).of(one.finding)
    return None if kept is None else kept.item_path
