"""The write of a Keep or Drop where its question points. A repository's review holds its own
records lock already. A scan's question names the checkout and the proposal name together: two
repositories can have the same name for a finding.

The checkout's lock is taken inside the home lock, never the reverse, so the judge and the review
can share the records without deadlock. A checkout off the list or with no state folder gets
nothing made in it, and the answer is kept for `review_waits.py`.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Final

from lem.addons.proposals import review_keep, review_saved
from lem.app.asks import inbox_read
from lem.store import places, reviewer_items

if TYPE_CHECKING:
    import datetime as dt

    from lem.addons.proposals.review_picks import Answered

# The checkouts of the machine's list, by their paths as the list gives them: those a question of
# the scan's review may write into, while their state folders are there.
type Here = frozenset[str]

# No checkout reads: the caller of a repository's review, whose questions name none.
NOWHERE: Final[Here] = frozenset()


def folder_of(state: Path, checkout: str | None) -> Path:
    """The state folder a pick on a question of the review of `state` writes into: that of the
    checkout `checkout` when the question names one, else `state`."""
    if checkout is None:
        return state
    return Path(checkout) / places.STATE


def reads(checkout: str, here: Here) -> bool:
    """Whether the checkout `checkout` reads now: it is of `here`, and its state folder is
    there."""
    return checkout in here and (Path(checkout) / places.STATE).is_dir()


def written(
    state: Path, one: Answered, today: dt.date, here: Here
) -> review_saved.Saved:
    """Write the answer `one` to a question of the review of `state`, a Keep or a Drop of its
    finding, and give it as saved on `today`: taken when the write took effect, waiting when
    its question names a checkout that does not read now (`reads`), else not taken with
    why."""
    said = inbox_read.said_of(one.answer)
    pick = review_saved.picked_of(said)
    if pick is None:
        return review_saved.neither(said, one.reply, today)
    if one.checkout is not None and not reads(one.checkout, here):
        why = f"it waits for the checkout {one.checkout}, which does not read now"
        return review_saved.Saved(
            pick=pick,
            taken=False,
            day=today,
            note=said.note,
            reply=one.reply,
            why=why,
            waits=True,
        )
    answer = review_keep.Answer(pick=one.pick, review=one.day, note=said.note)
    why = applied(state, one, pick, answer, today)
    return review_saved.Saved(
        pick=pick,
        taken=why is None,
        day=today,
        note=said.note,
        reply=one.reply,
        why=why,
    )


def each_written(
    state: Path, answered: tuple[Answered, ...], today: dt.date, here: Here
) -> tuple[tuple[Answered, review_saved.Saved], ...]:
    """Write each answer of `answered` to a question of the review of `state` (`written`),
    the machine's list being `here`, and give each with its answer as saved on `today`."""
    return tuple((one, written(state, one, today, here)) for one in answered)


def applied(
    state: Path,
    one: review_saved.Question,
    pick: review_saved.Picked,
    answer: review_keep.Answer,
    today: dt.date,
) -> str | None:
    """Write the Keep or the Drop `pick` of the finding of `one` into the state folder its
    question names, under that folder's records lock when it is a checkout's; None when it took
    effect, else why it is no write."""
    write = review_keep.kept if pick == "keep" else review_keep.dropped
    if one.checkout is None:
        return write(state, one.finding, answer, today)
    there = folder_of(state, one.checkout)
    if not there.is_dir():
        return f"the checkout {one.checkout} has no state folder {there} now"
    with reviewer_items.held(there):
        return write(there, one.finding, answer, today)
