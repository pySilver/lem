"""The parts under the plan's question and the lead's summary in a task that went alone
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 5 and decision 6): each
option Lem took for the owner first, then the approved criteria and the other decisions, each in
a closed fold (`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 8).
The question over them is the plan's own, with the plan attached and its choices Build and Drop.
A task that never went alone gets none of these parts.

A task went alone at any time by the one rule the pull request's head reads too
(`model/task/went_alone.py`): his "go alone" or his "busy" of Lem 0.4.26 left its merge mark,
Lem took an option for him, or its word or a night sends it alone; the mark and the picks stay
after his "with me" or his "back" of that release, so the message still names them.

Each line is Lem's own, read from the task's record: a decision in the form of the pull request's
part of the decisions (`app/landing/pr_decisions.py`, `merge_picks.py`), and each criterion with
the steps of its case. The parts stand under the question, outside its block, and each line that
would open a block of the Inbox is unblocked (`model/criteria/unblocked.py`), so no text of an
agent's eats or adds a question.
"""

from typing import TYPE_CHECKING

from lem.app.landing import merge_picks, pr_decisions
from lem.model.asks.criteria_page import fold
from lem.model.criteria.unblocked import unblocked
from lem.model.task import went_alone
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.records.criterion import Criterion
    from lem.records.record import Record

PICKS = "## The options Lem took for the owner"
CRITERIA = "The approved criteria"
OTHERS = "The other decisions"
NO_PICK = "Lem took no option for the owner."
NO_CRITERIA = "No criteria are on record."
NO_OTHER = "No other decision is on record."
LEM = "lem"


def criterion_lines(one: Criterion) -> str:
    """One criterion: its number and sentence, and the steps of its case under it."""
    steps = (f"   {step}" for step in one.case)
    return "\n".join((f"{one.number}. {one.text}", *steps))


def others(record: Record) -> tuple[str, ...]:
    """The line of each decision of the record that Lem did not take for the owner."""
    one_lab = merge_picks.one_lab_of(record)
    return tuple(
        pr_decisions.line_of(found, one_lab)
        for found in record.task.decisions
        if isinstance(found, Taken) and found.by != LEM
    )


def part(heading: str, lines: tuple[str, ...], empty: str) -> str:
    """A part under its heading: its lines, or the one line that says it has none."""
    shown = "\n".join(lines) if lines else empty
    return unblocked(f"{heading}\n\n{shown}")


def folded(title: str, lines: tuple[str, ...], empty: str) -> str:
    """A part in a closed fold titled `title`: its lines, or the one line that says it has
    none."""
    shown = "\n".join(lines) if lines else empty
    return fold(title, unblocked(shown)) or ""


def parts(found: RowFacts) -> tuple[str, ...]:
    """The parts under the plan's summary of a task that went alone, in their order; none
    for a task that never did."""
    record = found.look.record
    task = record.task
    if went_alone.since(task) is None:
        return ()
    criteria = tuple(map(criterion_lines, task.criteria.criteria))
    return (
        part(PICKS, merge_picks.lines(record), NO_PICK),
        folded(CRITERIA, criteria, NO_CRITERIA),
        folded(OTHERS, others(record), NO_OTHER),
    )
