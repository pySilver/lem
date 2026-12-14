"""The owner's answers that wait for their checkout: a Keep or a Drop on a question of the scan's
review whose checkout did not read when a read saved it (`review_saved.Saved.waits`), written once
that checkout reads again (`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 4, decision
3).

His one answer is never lost to a withdrawal or a replacement of its review, and he is never asked
it again: a read saves it on its question as waiting, also at the last read of a review that was
replaced or withdrawn, and each later read of his picks writes it before anything else, from
`review/sent.json` alone (the pick, his note and reply, the review's message and day, the
question's key and checkout), with no read of the Inbox. It looks at every review, a closed one
too, whose question holds a waiting answer, and only at a question whose checkout reads now
(`review_writes.reads`). The write is the one of every pick (`review_writes.applied`): taken, or
not taken with why when its finding was closed meanwhile (`review_keep.refused`). While it waits,
its finding stays open, and no choice of the scan asks it, since the choice reads only the
checkouts that read.

The caller, `review_picks.saved`, holds the lock of the folder of `sent.json`.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import review_keep, review_sent, review_writes
from lem.addons.proposals.review_saved import Picked, Saved
from lem.records.base import Day, Frozen

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path


class Waiting(Frozen, frozen=True, kw_only=True):
    """An answer saved as waiting for its checkout: the number of its review and its day, the
    finding its question asks and that finding's checkout, the review's message and the
    question's key, his Keep or Drop, and the answer as saved."""

    review: int
    day: Day
    finding: str
    checkout: str
    message: str
    key: str
    picked: Picked
    saved: Saved

    @property
    def pick(self) -> str:
        """The question's `MESSAGE/KEY`, which binds the pick."""
        return f"{self.message}/{self.key}"


def ready(
    entries: review_sent.Entries, here: review_writes.Here
) -> tuple[Waiting, ...]:
    """Each answer of `entries` that waits for its checkout, in a review closed or not, whose
    checkout reads now, the machine's list being `here`."""
    found = (
        waiting_of(entry, asked)
        for entry in entries.entries
        if entry.kind == review_sent.REVIEW
        for asked in entry.findings
    )
    return tuple(
        one
        for one in found
        if one is not None and review_writes.reads(one.checkout, here)
    )


def waiting_of(entry: review_sent.Entry, asked: review_sent.Asking) -> Waiting | None:
    """The answer to the question `asked` of the review `entry` when it waits for its
    checkout; None for any other question."""
    saved = asked.pick
    if saved is None or not saved.waits or saved.pick is None:
        return None
    if asked.checkout is None or asked.key is None or entry.message is None:
        return None
    return Waiting(
        review=entry.number,
        day=entry.day,
        finding=asked.finding,
        checkout=asked.checkout,
        message=entry.message,
        key=asked.key,
        picked=saved.pick,
        saved=saved,
    )


def written(state: Path, one: Waiting, today: dt.date) -> Saved:
    """Write the answer `one`, which waited for its checkout, into that checkout, and give it
    as saved on `today`: taken when the write took effect, else not taken with why."""
    saved = one.saved
    answer = review_keep.Answer(pick=one.pick, review=one.day, note=saved.note)
    why = review_writes.applied(state, one, one.picked, answer, today)
    return msgspec.structs.replace(
        saved, taken=why is None, day=today, why=why, waits=False
    )


def saves_of(
    state: Path, entries: review_sent.Entries, today: dt.date, here: review_writes.Here
) -> tuple[tuple[Waiting, Saved], ...]:
    """Write each answer of `entries` that waits for a checkout that reads now, the machine's
    list being `here`, and give each with its answer as saved on `today`."""
    found = ready(entries, here)
    return tuple((one, written(state, one, today)) for one in found)
