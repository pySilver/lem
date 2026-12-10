"""The steps a task's first line names when the task runs without the owner, as its record says
(`model/owner/way.py`, `autonomous`;
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1): in place of his
interview and his yes, the personas read its criteria and it runs to a pull request whose merge
is his. An investigation first names the same steps as with him (`first_steps.investigation`).
"""

from typing import TYPE_CHECKING

from lem.model.task import first_steps
from lem.model.task.first_words import correction

if TYPE_CHECKING:
    from lem.model.task.first_line import Line
    from lem.model.task.first_words import Words

AUTONOMOUS = "It runs without you to its pull request, and its merge is yours."
WITHOUT_HIM = (
    "a lead writes acceptance criteria, the personas read them, and nothing asks you."
)


def steps(line: Line, named: str | None) -> Words:
    """The steps of the path the read named, without him: the fast track to the pull request,
    or the standard track whose criteria the personas read, with or without an interview; a
    stop at the plan of Lem 0.4.26's "go alone, plan only" still says so."""
    if line.then == "investigation":
        return first_steps.investigation(line, named)
    fast = line.then == "fast"
    first = (
        first_steps.FAST_STEPS
        if fast
        else f"{first_steps.standard(line)} {WITHOUT_HIM}"
    )
    if fast and line.task.after:
        first = first.replace("Fast", "Then the fast", 1)
    stop = line.task.plan_only and not fast
    after = first_steps.after_that(line) if stop else AUTONOMOUS
    return (first, after, correction(named, fast=fast))
