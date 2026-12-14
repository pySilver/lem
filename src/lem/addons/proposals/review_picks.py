"""The read of the owner's picks from a review thread, a repository's or the scan's in Lem's home
folder: each Keep or Drop he sent on a question of a review is saved once, for the finding that
question asks, and takes effect only on a finding still open
(`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task 3; decisions 9 and 12 of
`docs/plans/2026-12-13-periodic-review-one-message.md`).

A pick is bound by its message and its key, `MESSAGE/KEY`, never by its question's number or its
words: the read takes the Inbox's own record of each question of a review in the review's message,
and only in the state `sent` with an answer, as `app/asks/inbox_read.sent` reads one, so a pick he
has not sent yet answers nothing, and a reply that answers Monday's question 2 and Tuesday's
question 4 binds each to its own finding. It reads `review/sent.json` first, and reads the Inbox
only while a review that is not closed holds a question with a key and no saved answer; then it
reads each thread of those reviews once (the review thread), outside the lock of the folder that
holds `sent.json`.

Under that lock it reads `sent.json` again, and for each answered question that holds no saved
answer: a Keep or a Drop calls the write of `review_keep.py` in the state folder its question
names, under that folder's records lock when the question names a checkout (`review_writes.py`;
`docs/plans/2026-12-14-scan-review-in-lem-home.md`, decisions 2 and 3), which takes effect on an
open finding, or on one that this same pick decided before it was cut off (decision 3 of the
part), and says why not on any other; an answer that names neither (his own words, a skipped
question, no label) writes nothing (decision 4 of the part, `review_saved.picked_of`). Each is
saved on its question, taken, or not taken with why (`review_saved.Saved`). Then each review that
was `replaced` or `withdrawn` when the read began is closed: the Inbox lets no answer of its
questions go after that, so this read was the last that could find one (decision 2 of the part).
The current review is never closed. Both go in one write of `sent.json`, after the writes of the
picks, so a stop between them leaves findings that name their pick, which the next read
finishes.

The board's look, `lem proposals review` and the tell after its send call it.
"""

from typing import TYPE_CHECKING, Final

from lem.addons.proposals import (
    noting,
    review_findings,
    review_saved,
    review_sent,
)
from lem.addons.proposals.review_writes import folder_of, written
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
    and his note on it."""

    finding: str
    checkout: str | None = None
    review: int
    why: str
    note: str | None = None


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


def taken(threads: noting.Threads, state: Path, today: dt.date) -> Taken:
    """Save each pick the owner sent on a question of a review of the place whose folder is
    `state` (a repository's state folder, or Lem's home folder) and no read saved yet, on
    `today`, then close each review the Inbox ended before the read began: what it saved and
    closed."""
    entries = review_sent.read(state).entries
    ended = tuple(
        one.number
        for one in entries
        if one.kind == review_sent.REVIEW
        and not one.closed
        and one.state in REVIEW_ENDED
    )
    reviews = waiting(entries)
    if not reviews and not ended:
        return Taken()
    answered = answers_of(threads, reviews)
    with reviewer_items.held(state):
        return saved(state, answered, ended, today)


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
) -> Taken:
    """Under the lock of the folder `state`: write each answer of `answered` whose question
    holds no saved answer in `sent.json` now, save it there, close each review of `ended` no
    read closed, and give what it saved and closed."""
    entries = review_sent.read(state)
    fresh = tuple(one for one in answered if review_saved.unsaved(entries, one))
    saves = tuple((one, written(state, one, today)) for one in fresh)
    shut = review_saved.open_of(entries, ended)
    if saves or shut:
        review_sent.write(state, review_saved.moved(entries, saves, shut))
    return result_of(state, saves, shut)


def result_of(
    state: Path,
    saves: tuple[tuple[Answered, review_saved.Saved], ...],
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
    pair: tuple[Answered, review_saved.Saved],
) -> Took | NotTaken:
    """The answer of `pair` to a question of the review of `state` as the read saved it: a
    pick taken, with the item path of a Keep as `findings.json` of the state folder it went
    into holds it, or an answer not taken, with why."""
    one, pick = pair
    if not pick.taken or pick.pick is None:
        why = pick.why or "the owner's answer was not taken"
        return NotTaken(
            finding=one.finding,
            checkout=one.checkout,
            review=one.review,
            why=why,
            note=pick.note,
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


def item_of(state: Path, one: Answered) -> str | None:
    """The item path of the finding of `one`, kept, as `findings.json` of the state folder its
    question names holds it."""
    there = folder_of(state, one.checkout)
    kept = review_findings.read(there).of(one.finding)
    return None if kept is None else kept.item_path
