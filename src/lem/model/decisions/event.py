"""The document of a pick by time (`model/owner/picked.py`), `event-N.md` in the task's folder:
the task's session writes it when it goes on after the pick, and brings it up to date before the
pull request is proposed. The owner reads it far from the task, and rules on the outcome, not on
the code (his words of 2026-12-01: "I need to review a document that describes whole context of
the event and what it caused").

Its parts are checked as a breaker's are (`document.py`): each is there and holds what it must,
not how it reads. `templates/event.md` of the skill is its form. `lem land propose` refuses a
task with a pick whose document lacks a part.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import fences
from lem.model.decisions import document
from lem.model.decisions.parts import BULLET, FEWEST_STEPS, steps
from lem.model.owner import picked

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.decisions import Taken
    from lem.records.task import Task

# Each part by the words its heading opens with, and what its text must hold.
PARTS = MappingProxyType(
    {
        "what was asked": (
            "the question as the card asked it: what was agreed, the case in numbered steps, "
            "and each option with the end of its story"
        ),
        "what lem took": "the option Lem took, when, and how long the card waited",
        "what was built on it": "what the task built on that option, in plain words",
        "the other options": (
            "each other option by its label, with what a change to it would cost now"
        ),
        "the ruling": (
            "the owner's four ways, one item each: approve, changes, start again another "
            "way, drop"
        ),
    }
)
# The owner's four ways to rule on the event.
WAYS = 4


def missing(text: str, name: str, decision: Taken) -> list[str]:
    """Each part the document `name` lacks, or does not fill as it must, for the pick
    `decision`."""
    rows = text.splitlines()
    code = fences.fenced(rows, name)
    found = document.parted(rows, code, PARTS)
    others = [label for label in decision.options if label != decision.chose]
    lacked = [
        f"## {part.capitalize()} ({PARTS[part]})"
        for part in PARTS
        if not holds(part, "\n".join(found.get(part, ())), others)
    ]
    if not document.title_line(rows, code):
        lacked.insert(0, "a first line # that says what Lem took, in one sentence")
    return lacked


def holds(part: str, body: str, others: list[str]) -> bool:
    """Whether the text `body` of the part `part` holds what it must: the case in steps, each
    other option by its label, the four ways."""
    if not body.strip():
        return False
    if part == "what was asked":
        return steps(body) >= FEWEST_STEPS
    if part == "the other options":
        return all(label.casefold() in body.casefold() for label in others)
    if part == "the ruling":
        return len(BULLET.findall(body)) >= WAYS
    return True


def refused(task: Task, texts: Mapping[int, str]) -> Refusal | None:
    """The refusal of a task with a pick by time whose document, by the pick's number in
    `texts` ("" when the file is not there), is not whole; None when each is."""
    for decision in picked.picks(task):
        name = picked.document(decision)
        text = texts.get(decision.id, "")
        lacked = missing(text, name, decision) if text.strip() else ["the file itself"]
        if lacked:
            listed = "; ".join(lacked)
            return Refusal(
                "event-document",
                f"{task.slug} took decision {decision.id} by time, and {name} in its folder "
                f"is no event's document yet: it lacks {listed}",
                f"the task's session writes {name} in the folder that lem task dir "
                f"{task.slug} names, in the form of templates/event.md of the skill: the "
                "owner reads it before his merge",
            )
    return None
