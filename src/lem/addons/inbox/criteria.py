"""The criteria that wait for the owner's yes, above their question in the task's Inbox thread:
the text of `criteria.md` in the task's folder as the task's session wrote it, so that he says yes
to what he reads (the fast track's one criterion with its case, or the standard track's set).

The text always goes in one code fence, longer than any run of backticks in it, so that no line
of it is read as a block, a fence or a choice of the Inbox, and a cut leaves nothing open. A text
of more than MAX_LINES lines shows its first MAX_LINES, with a line that gives the count and says
where the whole text is: the message attaches no file, since the Inbox reads question blocks out
of an attached Markdown file. The load part comes first, in a fence of its own, outside that
bound, so that no cut hides the numbers his yes approves. The grilling of the criteria comes after
them: Lem's own lines, then what the agents wrote in one fence of its own, as literal text.
"""

from typing import TYPE_CHECKING

from lem.app.criteria import grilled
from lem.app.criteria.where import NAME
from lem.model.criteria.layout import load_in
from lem.model.criteria.literal import fenced

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task

# How many lines of the criteria the question shows (the lead's choice: a set of five criteria
# with their cases and tests is about 40 lines; an unmeasured estimate).
MAX_LINES = 60
# The load part as the question shows it, above the criteria.
LOAD = "## The load\n\n{0}"


def shown(text: str) -> str:
    """The criteria of `text` as the question shows them: the load first, then the text."""
    load = load_in(text)
    first = f"{fenced(LOAD.format(load))}\n\n" if load else ""
    lines = text.splitlines()
    block = fenced("\n".join(lines[:MAX_LINES]))
    if len(lines) <= MAX_LINES:
        return f"{first}{block}"
    told = (
        f"The first {MAX_LINES} of its {len(lines)} lines: the whole text is on the task's "
        f"Criteria tab, and in {NAME} of the task's folder."
    )
    return f"{first}{block}\n\n{told}"


def grilled_of(folder: Path, task: Task) -> str | None:
    """The grilling of the criteria of `task`, whose folder is `folder`: Lem's lines, each a
    paragraph, then the fenced block of what the agents wrote; None with no grilling."""
    told = grilled.told_in(task, folder)
    parts = (*told.checks, told.block)
    return "\n\n".join(filter(None, parts)) or None
