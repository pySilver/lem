"""The document of a pick by time (`model/owner/picked.py`), `event-N.md` in the task's folder.
The owner reads it far from the task, and rules on the outcome, not on the code (his words of
2026-12-01: "I need to review a document that describes whole context of the event and what it
caused").

Lem 0.4.19 wrote it at the pick, with the facts it held: what was asked, from the card's parts,
what Lem took and when, how a later "no" undoes it, and his four ways to rule. The task's
session writes the two parts only it knows, in the place of the lines that hold the mark `MARK`:
what was built on the option, and what a change to each other option would cost now. `lem land
propose` refuses a task whose document lacks a part or still holds the mark; the check judges no
prose. The pick by time is parked, and only a task of that release still holds a pick: the
two-release rule.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import fences
from lem.model.decisions import document
from lem.model.owner import picked

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.task import Task

# Each part by the words its heading opens with, and what its text holds.
PARTS = MappingProxyType(
    {
        "what was asked": "the question as the card asked it, which Lem writes",
        "what lem took": "the option Lem took and when, which Lem writes",
        "what was built on it": "what the task built on that option, in plain words",
        "the other options": "what a change to each other option would cost now",
        "the ruling": "the owner's four ways, which Lem writes",
    }
)
# The one stable mark of a line that the task's session writes, and the two placeholders that
# carry it: the check looks for the mark, never for the words beside it.
MARK = "<!-- lem: write this part -->"
BUILT = f"{MARK} What the task built on this option, in plain words."
COST = f"{MARK} What a change to this option would cost now."


def missing(text: str, name: str) -> list[str]:
    """Each part the document `name` lacks, or whose placeholder it still holds."""
    bodies, titled = parted(text, name)
    lacked = [
        f"## {part.capitalize()} ({needs})"
        for part, needs in PARTS.items()
        if not written(bodies.get(part, ""))
    ]
    if not titled:
        lacked.insert(0, "a first line # that says what Lem took")
    return lacked


def parted(text: str, name: str) -> tuple[dict[str, str], bool]:
    """The text of each part of the document, and whether it has its first line #."""
    rows = text.splitlines()
    code = fences.fenced(rows, name)
    titled = bool(document.title_line(rows, code))
    return joined(document.parted(rows, code, PARTS)), titled


def joined(found: dict[str, list[str]]) -> dict[str, str]:
    """Each part's lines as one text."""
    return {part: "\n".join(lines) for part, lines in found.items()}


def written(body: str) -> bool:
    """Whether a part holds words and no placeholder."""
    return bool(body.strip()) and MARK not in body


def refused(task: Task, texts: Mapping[int, str]) -> Refusal | None:
    """The refusal of a task with a pick by time whose document, by the pick's number in
    `texts` ("" when the file is not there), is not whole; None when each is."""
    for decision in picked.picks(task):
        name = picked.document(decision)
        text = texts.get(decision.id, "")
        lacked = missing(text, name) if text.strip() else ["the file itself"]
        if lacked:
            listed = "; ".join(lacked)
            return Refusal(
                "event-document",
                f"{task.slug} took decision {decision.id} by time, and {name} in its folder "
                f"is not whole: it lacks {listed}",
                f"the task's session writes each part {name} lacks, and each line of it that "
                f"holds {MARK}, in the folder that lem task dir {task.slug} names, and runs "
                "this step again",
            )
    return None
