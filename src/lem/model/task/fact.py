"""The question for one more fact after a bug was not reproduced
(`docs/plans/2026-12-05-one-question-one-place.md`, task 3): its one place is the board's server's
message in the owner's Inbox, which shows the hold's line, so the question (each try in a few
words, and the one fact asked) is that line, `FACT: QUESTION`."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.model.task.investigation import Findings

UNREPRODUCED = "not-reproduced"
FACT = "the investigation waits for one more fact"


def refusal(given: Findings) -> str | None:
    """Why the question for one more fact is missing or out of place, or None: not-reproduced
    asks it on one line, and no other call asks one."""
    asked = given.question
    if given.call != UNREPRODUCED:
        return None if asked is None else "question goes with the call not-reproduced"
    lines = (asked or "").splitlines()
    if len(lines) != 1 or not lines[0].strip():
        return (
            "not-reproduced asks the owner for one more fact: question is one line, "
            "each try in a few words and the one fact asked"
        )
    return None


def line_of(question: str | None) -> str:
    """The line of the wait for one more fact: `FACT: QUESTION`, or `FACT` alone for a
    caller that has no question."""
    asked = " ".join((question or "").split())
    return f"{FACT}: {asked}" if asked else FACT
