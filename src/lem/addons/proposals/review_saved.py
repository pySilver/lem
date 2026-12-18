"""Save the first sent answer on its question in `review/sent.json` so another read leaves it
alone. Keep the reply, his words, the day and why a pick was not taken. Only one bare Keep or
Drop decides. A skip, other words or no label decides nothing.

A scan pick whose checkout cannot be read waits here for `review_waits.py`. Save answers and
close reviews on the entries read under the records' lock. Read past keys a later release adds
(`lem.records.base`).
"""

from typing import TYPE_CHECKING, Final, Literal, Protocol

import msgspec

from lem.records.base import Day, Frozen

if TYPE_CHECKING:
    import datetime as dt

    from lem.addons.proposals.review_sent import Entries
    from lem.model.asks.answer_lines import Said

type Picked = Literal["keep", "drop"]

# The labels of a review's question (`review_message.CHOICES`), as the Inbox gives each back.
KEEP: Final = "Keep"
DROP: Final = "Drop"


class Question(Protocol):
    """A question of a review that an answer was read for: the number of its review, its key
    in the review's message, the finding it asks, and that finding's checkout in the scan's
    review, None in a repository's."""

    @property
    def review(self) -> int: ...
    @property
    def key(self) -> str: ...
    @property
    def finding(self) -> str: ...
    @property
    def checkout(self) -> str | None: ...


class Saved(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """His answer to one question as a read saved it: the pick it names, None when it names
    neither Keep nor Drop; whether it was taken, and the day it was saved; his note, his own
    words under `Other` or in the text box, the reply that sent it, and why it was not taken;
    and whether it waits for the checkout its question names, which did not read when it was
    saved (`review_waits.py`): a Keep or a Drop not taken yet, which a later read writes."""

    pick: Picked | None
    taken: bool
    day: Day
    note: str | None = None
    words: str | None = None
    reply: str | None = None
    why: str | None = None
    waits: bool = False


# Each answer a read saves, with the question it answers.
type Saves = tuple[tuple[Question, Saved], ...]


def picked_of(said: Said) -> Picked | None:
    """Keep or Drop, when his answer `said` picks that one label alone and carries no words of
    his under `Other` or in the text box; else None."""
    if said.skipped or said.other or said.text:
        return None
    if said.picks == (KEEP,):
        return "keep"
    if said.picks == (DROP,):
        return "drop"
    return None


def neither(said: Said, reply: str | None, today: dt.date) -> Saved:
    """His answer `said`, which names neither Keep nor Drop, sent by the reply `reply`, saved
    on `today` as not taken, with why and his words."""
    words = said.other or said.text
    labels = ", ".join(said.picks) or "no label"
    shown = words or labels
    why = f"the owner's answer names neither Keep nor Drop: {shown}"
    if said.skipped:
        why = "the owner skipped the question"
    return Saved(
        pick=None,
        taken=False,
        day=today,
        note=said.note,
        words=words,
        reply=reply,
        why=why,
    )


def unsaved(entries: Entries, question: Question) -> bool:
    """Whether `question` holds no saved answer in `entries`."""
    entry = entries.of(question.review)
    asked = (one for one in entry.findings if one.key == question.key)
    found = next(asked, None)
    return found is not None and found.pick is None


def open_of(entries: Entries, numbers: tuple[int, ...]) -> tuple[int, ...]:
    """Each review of `numbers` that no read closed in `entries`."""
    return tuple(number for number in numbers if not entries.of(number).closed)


def moved(entries: Entries, saves: Saves, shut: tuple[int, ...]) -> Entries:
    """`entries` with each answer of `saves` saved on its question, and each review of `shut`
    closed."""
    for question, pick in saves:
        entries = saved_on(entries, question, pick)
    return closed_all(entries, shut)


def saved_on(entries: Entries, question: Question, pick: Saved) -> Entries:
    """`entries` with `pick` saved on `question`."""
    entry = entries.of(question.review)
    asked = tuple(
        msgspec.structs.replace(one, pick=pick) if one.key == question.key else one
        for one in entry.findings
    )
    return entries.put(msgspec.structs.replace(entry, findings=asked))


def closed_all(entries: Entries, numbers: tuple[int, ...]) -> Entries:
    """`entries` with each review of `numbers` closed: no read looks at it again."""
    for number in numbers:
        shut = msgspec.structs.replace(entries.of(number), closed=True)
        entries = entries.put(shut)
    return entries
