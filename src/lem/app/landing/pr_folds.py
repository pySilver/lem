"""The closed folds of the proposal's details, under its decision, its results and its
explainers (`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5 and task 5): the
request, the criteria, the checks and the notes each in a `<details>` fold the forge draws closed,
and the decisions in two of them, which the body of the pull request holds too.

"Decided without a person" holds every decision of the record that the owner did not take, each
by its line (`pr_decisions.line_of`), then the decisions of the build's notes; with none, its
`none`, so a decision Lem takes after the proposal finds it (`merge_fold.py`). "Decided with the
owner" holds each stop of the breaker and each decision he took. So no decision the text listed
before the folds leaves it. The body of the pull request holds the two folds with each decision's
line alone (`lined`); the details of the proposal, its whole text, hold each line with its story
after it where one is stored (`told`, `pr_stories.story_lines`)
(`docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`, task 1).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import pr_decisions, pr_notes, pr_stories
from lem.app.landing.pr_inputs import Block
from lem.model.landing.propose_notes import lines_of
from lem.records.decisions import Breaker, Taken

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.landing.pr_inputs import Lines
    from lem.model.decisions.experts import OneLab
    from lem.model.landing.propose_notes import Notes
    from lem.records.record import Record

WITHOUT = "Decided without a person"
CHECKS = "Checks"
NOTES = "Notes of the build"
WITH = "Decided with the owner"
NONE = "none"
CLOSE = "</details>"
# The first line of a fold, around its summary.
SUMMARY = ("<details><summary>", "</summary>")
# The heading of the decisions in the build's notes (`propose_lines.NOTES`), whose lines go into
# the fold of the decisions taken without a person.
NOTED = "## Decisions"
FROM_NOTES = "From the notes of the build:"

# How a fold of the decisions tells one decision: its line alone (`lined`), or with its story
# (`told`).
type Teller = Callable[[Taken, OneLab], Lines]


def opening(summary: str) -> str:
    """The first line of the fold named `summary`."""
    start, end = SUMMARY
    return f"{start}{summary}{end}"


def named(block: Block) -> str | None:
    """The name of a part of the text (`pr_size.py`): a block's heading, or a fold's summary,
    which its first line keeps; None for a block with neither."""
    if block.heading:
        return block.heading
    first = block.lines[0] if block.lines else ""
    start, end = SUMMARY
    if first.startswith(start) and first.endswith(end):
        return first.removeprefix(start).removesuffix(end)
    return None


def fold(summary: str, lines: Lines) -> Block:
    """A closed fold named `summary` around `lines`, a blank line on each side, so the forge
    draws the Markdown inside it."""
    ends_blank = lines[-1:] == ("",)
    inside = lines[:-1] if ends_blank else lines
    return Block(lines=(opening(summary), "", *inside, "", CLOSE))


def lined(decision: Taken, one_lab: OneLab) -> Lines:
    """One decision's line, with no story: as the body of the pull request holds it."""
    return (pr_decisions.line_of(decision, one_lab),)


def told(decision: Taken, one_lab: OneLab) -> Lines:
    """One decision's line, and its story folded after it where one is stored, with a blank
    line after the story so a line after it is Markdown again."""
    line = pr_decisions.line_of(decision, one_lab)
    if decision.story is None and decision.chart is None:
        return (line,)
    return (line, *pr_stories.story_lines(decision), "")


def without(record: Record, one_lab: OneLab, noted: Lines, tell: Teller) -> Block:
    """The fold of each decision no person took, each as `tell` gives it, the record's then
    the notes' (`noted`), or its `none`."""
    taken = tuple(
        line
        for found in record.task.decisions
        if isinstance(found, Taken) and found.by != "owner"
        for line in tell(found, one_lab)
    )
    notes = ("", FROM_NOTES, "", *noted) if noted else ()
    return fold(WITHOUT, (*(taken or (NONE,)), *notes))


def parted(notes: Notes) -> tuple[Lines, Notes]:
    """The lines of the notes' decisions, empty for a lone `none`, and the notes without
    that part, whose other parts keep their own fold."""
    parts = tuple(found for found in notes.parts if found.heading == NOTED)
    said = tuple(line for found in parts for line in found.lines)
    rest = tuple(found for found in notes.parts if found.heading != NOTED)
    kept = pr_notes.no_media("\n".join(said)) if lines_of(said) else ()
    return kept, replace(notes, parts=rest)


def flat(blocks: tuple[Block, ...]) -> Lines:
    """Blocks as the template prints them, as the lines of one fold: each its heading and its
    lines, a blank line between two."""
    printed: list[str] = []
    for one in blocks:
        heading = (one.heading, "") if one.heading and one.lines else ()
        gap = ("",) if printed else ()
        printed.extend((*gap, *heading, *one.lines))
    return tuple(printed)


def blocks(
    record: Record, one_lab: OneLab, noted: Lines, tell: Teller = told
) -> tuple[Block, ...]:
    """The two folds of the decisions, each decision as `tell` gives it: the one without a
    person always, the owner's when it holds a line."""
    task = record.task
    stops = tuple(
        pr_decisions.breaker_line(task, found)
        for found in task.decisions
        if isinstance(found, Breaker)
    )
    his = tuple(
        line
        for found in task.decisions
        if isinstance(found, Taken) and found.by == "owner"
        for line in tell(found, one_lab)
    )
    both = (*stops, *his)
    owners = (fold(WITH, both),) if both else ()
    return (without(record, one_lab, noted, tell), *owners)
