"""The pull request's line of each Repair of the owner's on record: at the merge call
(`Landing.repairs`, also one whose builder ended with no commit) and at the review's stop (the
`repair` answers of `Landing.answers`). Each line says where and when he gave it, from the proof
of his word, apart from the fix the agent proposed, and his note or his own words.

The Repairs part lists them before the repairs' lists of the commits (`pr_repair_lists.py`),
and the merge puts them in the body it edits (`merge_notes.body_of`), so that a merge after a
Repair that made no commit still shows it.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.landing.record import StopAnswer
    from lem.records.landing.repair import OwnerRepair
    from lem.records.owner_word import OwnerWord

SHORT = 9
# Where his word came from, as a line says it.
SOURCES = MappingProxyType(
    {
        "reply": "his reply in the Inbox",
        "typed": "his sentence typed in the task's session",
        "page": "his answer on Lem's page",
    }
)


def lines(landing: Landing | None) -> tuple[str, ...]:
    """The line of each Repair of his on record, those at the merge call first; none with
    none."""
    found = landing or Landing()
    merges = tuple(map(merge_line, found.repairs))
    stops = (stop_line(one) for one in found.answers if one.answer == "repair")
    return (*merges, *stops)


def proof_of(word: OwnerWord | None) -> str:
    """Where and when he gave his word, in parentheses."""
    if word is None:
        return "(his word is not on record)"
    source, when = SOURCES[word.source], word.when()
    return f"({source}, {when})"


def merge_line(repair: OwnerRepair) -> str:
    """The line of his Repair at the merge call on the tip he asked to repair."""
    short = repair.tip[:SHORT]
    head = f"- The owner answered Repair at the merge call on commit {short}"
    if repair.fix is not None:
        said = f"the fix was the merge agent's: '{one_line(repair.fix)}'"
        said = f"{said}{note_of(repair.note)}"
    elif repair.what is not None:
        said = f"his words: '{one_line(repair.what)}'"
    else:
        said = "the question of what to repair waits for his words"
    return finished(head, repair, said)


def stop_line(answer: StopAnswer) -> str:
    """The line of his Repair at the review's stop of its round."""
    head = f"- The owner answered Repair at the review's stop of round {answer.round}"
    said = f"the fixes were the review's{note_of(answer.note)}"
    return finished(head, answer, said)


def finished(head: str, repair: OwnerRepair | StopAnswer, said: str) -> str:
    """The line of one Repair: its `head`, where and when he gave it, what it sent (`said`),
    and its end with no commit."""
    proof = proof_of(repair.proof)
    return f"{head} {proof}; {said}{end_of(repair)}."


def note_of(note: str | None) -> str:
    """His note after the agent's fix, as his own words; nothing for a bare pick."""
    return "" if note is None else f"; his note: '{one_line(note)}'"


def end_of(repair: OwnerRepair | StopAnswer) -> str:
    """The end of a Repair whose builder committed nothing, with the builder's reason."""
    gone = repair.ended
    return "" if gone is None else f"; its builder made no commit: {one_line(gone.why)}"


def one_line(text: str) -> str:
    """`text` on one line."""
    return " ".join(text.split())
