"""One answer of the owner held against the question it answers: a pick of an option the question
has, his words for a question in words, or no answer; and a fault for an answer Lem cannot read
as one (criterion 9 of `docs/plans/2026-12-04-questions-on-plannotator.md`; criterion 2 of
`docs/plans/2026-12-04-ask-answers-never-lost.md`).

A label is compared with the question's options with its spaces made one, as Plannotator writes
a label in one line. His own words for a choice question name no option, whether he wrote them
under `Other:` or in the answer's box with no pick: Lem takes no pick from them by itself. They
are a fault of words, the session's to read (`model/asks/unread.py`), and `lem ask took --typed`
takes them as his answer. A skip, or a note with no pick, answers nothing, and the question still
waits; the ask of a version of the mockup reads his notes with no pick by its own rule
(`mockup_end.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import late
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.model.asks.answer_lines import Said
    from lem.records.asks import Question

# The moment the Inbox took each message of a thread, by its id.
type Dates = Mapping[str, Moment]
type Picks = tuple[Pick, ...]


class Pick(Frozen, frozen=True, kw_only=True):
    """An answer Lem read: the question's number in the ask, the labels picked (none for
    words), the answer in words, his note, the Inbox reply that carried it, and the moment the
    Inbox took that reply (its `created_at`), when the take read it."""

    number: int
    picked: tuple[str, ...] = ()
    words: str
    note: str | None = None
    reply: str | None = None
    sent_at: Moment | None = None

    def repeats(self, question: Question) -> bool:
        """Whether a take read this pick before, which the Inbox gives again at each read of
        the thread: the answer on record of `question` itself, or a late answer a take said
        once (`late.read_before`)."""
        return late.read_before(question, self.reply)


def spaced(text: str) -> str:
    """`text` in one line, its spaces made one."""
    return " ".join(text.split())


def choice_fault(question: Question, said: Said) -> str | None:
    """Why the picks of `said` answer no choice of `question`, or None."""
    options = [spaced(option) for option in question.options]
    unknown = [pick for pick in said.picks if spaced(pick) not in options]
    if unknown:
        listed = ", ".join(options)
        return f"{unknown[0]!r} is no option of it (its options: {listed})"
    if question.block == "question" and len(said.picks) > 1:
        return f"{len(said.picks)} picks of a question that takes one"
    return None


def unpicked(question: Question, said: Said) -> bool:
    """Whether `said` gives his words in the answer's box of a choice question and picks none of
    its options."""
    return (
        question.block != "question-text"
        and not said.picks
        and not said.skipped
        and said.text is not None
    )


def words_fault(question: Question, said: Said) -> str | None:
    """Why the picks or the words of `said` answer `question` in no way Lem reads, or None: his
    words with no pick on a choice question are such a fault."""
    if unpicked(question, said):
        return f"his words {said.text!r} name no option of it, and he picked none"
    if question.block != "question-text":
        return choice_fault(question, said)
    return "a pick on a question in words" if said.picks else None


def pick_of(question: Question, said: Said, reply: str | None = None) -> Pick | None:
    """The answer `said` gives `question`, read with no fault; None when it answers nothing (a
    skip, or a note with no pick)."""
    if said.skipped:
        return None
    by_label = {spaced(option): option for option in question.options}
    picked = tuple(by_label[spaced(pick)] for pick in said.picks)
    words = said.text if question.block == "question-text" else ", ".join(picked)
    if not words:
        return None
    return Pick(
        number=question.number,
        picked=picked,
        words=words,
        note=said.note,
        reply=reply,
    )


def dated(picks: Picks, taken_at: Dates) -> Picks:
    """Each pick of `picks` with the moment the Inbox took the reply that sent it, as
    `taken_at` gives each message of the thread by its id; none for a pick with no reply, or
    whose reply the thread does not hold. So two answers that one take reads each keep their
    own reply's time."""
    found = ((one, taken_at.get(one.reply or "")) for one in picks)
    return tuple(replace(one, sent_at=moment) for one, moment in found)
