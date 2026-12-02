"""The owner's own words on record, the only words on which an approval of the criteria may rest
with no second yes (`lem criteria approve --words`).

His words are the note or the picked label of his newest answer on record for this task: his
typed change (the No that `lem criteria change --typed` records, or one the board of Lem 0.4.6
took) or the option he picked on a card of this task. A pick that Lem took by his settings is no
answer of his, and nor is a card that Lem closed. Any other text is refused: whether the session
wrote the criteria from those words and added nothing is a judgment no code makes, and the merge
agent reads it (`prompts/merge.md`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.decisions.words import spaced

if TYPE_CHECKING:
    from lem.records.questions import Answer
    from lem.records.task import Task

# The answers of his that carry words: his No with its note, and his pick on a card.
WORDED = frozenset(("no", "answered"))


def his(answer: Answer | None) -> bool:
    """Whether an answer on record is the owner's own, with words: not a pick by time."""
    return answer is not None and answer.decision is None and answer.option in WORDED


def newest(task: Task) -> Answer | None:
    """His newest answer on record that carries words."""
    found = [one.answer for one in task.questions if his(one.answer)]
    answers = [one for one in found if one is not None]
    return max(answers, key=lambda one: one.at, default=None)


def texts(answer: Answer) -> frozenset[str]:
    """The words of an answer of his: its note, and the label of a pick on a card."""
    said = {spaced(answer.note or "")}
    if answer.option == "answered":
        said.add(spaced(answer.label))
    return frozenset(said - {""})


def refused(task: Task, words: str) -> Refusal | None:
    """Why `words` are not his own words on record for `task`, or None when they are."""
    found = newest(task)
    if found is not None and spaced(words) in texts(found):
        return None
    slug = task.slug
    return Refusal(
        "not-his-words",
        f"{words!r} is not the note or the picked option of the owner's newest answer on "
        f"record for {slug}: nothing was approved",
        f"record his words first: his typed change, lem criteria change {slug} --typed --words "
        '"HIS NOTE", or his pick of an option on a card of this task (lem ask); then approve '
        "with those words as they are on record",
    )
