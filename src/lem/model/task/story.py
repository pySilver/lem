"""The words of a Today and After story that a task's first line quotes when the `## Outcome` of
its `task.md` holds no sentence of prose before its first step: the last step of the After run,
what the person sees after the change (`prompts/writing.md`, "The numbered story").

The run is the steps under the label "After", plain or bold, with or without its colon, or a
bold "After" whose line goes on with words that end in a colon ("**After**, the same run:").
A step holds the lines that wrap it and the paragraphs indented as far as its text, as Markdown
reads a list; a step inside it, a code block and a heading's lines are no words of it. A line
outside the list after a blank one ends the run, and a heading ends the section.
"""

import re

from msgspec.structs import replace

from lem.model.task import markdown, quotes
from lem.records.base import Frozen

LABEL = "after"
# A bold "After" and the rest of its line.
BOLD_LABEL = re.compile(r"\*\*after\*\*(.*)", re.IGNORECASE)


class Run(Frozen, frozen=True, kw_only=True):
    """The read so far: whether it is in the After run, the lines of its last step, the column
    of that step's text, whether the last line was blank, the fence of the code block it is in,
    and whether it is done."""

    after: bool = False
    step: tuple[str, ...] = ()
    inside: int | None = None
    blank: bool = False
    fenced: str = ""
    done: bool = False


def last_step(rows: list[str]) -> str | None:
    """The first sentence of the last step of the After run in the rows under `## Outcome`, or
    None when there is no such run or its step holds a few words."""
    run = Run()
    for row in rows:
        run = run_row(run, row)
        if run.done:
            break
    return quotes.quoted(run.step)


def labeled(line: str) -> bool:
    """Whether a line is the label of the After run: "After", bold or not, with or without a
    colon inside the bold or after it, or a bold "After" whose line goes on with words that end
    in a colon ("**After**, the same run:"). "After the refund, ..." is prose, and "**After**
    the refund | ..." the header of a table."""
    words = line.replace("*", "").rstrip(":")
    if words.strip().lower() == LABEL:
        return True
    bold = BOLD_LABEL.fullmatch(line)
    return bold is not None and bold[1].rstrip().endswith(":")


def run_row(run: Run, row: str) -> Run:
    """The read after one more row: a fence opens or closes a block, whose lines it passes."""
    fence = markdown.FENCE_ROW.match(row)
    if fence and markdown.closes(run.fenced, fence[2], fence[3]):
        return replace(run, fenced="" if run.fenced else fence[2])
    return run if run.fenced else run_line(run, row)


def run_line(run: Run, row: str) -> Run:
    """The read after a row outside a block: a heading ends the section, the label starts the
    run again, and a line of the run goes to its steps."""
    line = row.strip()
    if line.startswith("#"):
        return replace(run, done=True)
    if labeled(line):
        return Run(after=True)
    if run.after:
        return stepped(run, line, len(row) - len(row.lstrip()))
    return run


def stepped(run: Run, line: str, indent: int) -> Run:
    """The read after a line of the After run: a step opens the last step again, a line in it
    goes on it, and a line outside the list ends the run once it has a step."""
    inside = markdown.step_of(line, indent, run.inside, blank=run.blank)
    moved = replace(run, inside=inside, blank=not line)
    marker = markdown.STEP.match(line)
    if marker and (run.inside is None or indent < run.inside):
        return replace(moved, step=(line[marker.end() :],))
    if not line or marker:
        return moved
    if inside is not None and run.step:
        return replace(moved, step=(*run.step, line))
    return replace(moved, done=bool(run.step))
