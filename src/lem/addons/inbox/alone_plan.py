"""The parts under the plan's question and the lead's summary in a task that went alone
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 5 and decision 6): each
option Lem took for the owner first, then the approved criteria and the other decisions, each in
a closed fold (`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 8).
The question over them is the plan's own, with the plan attached and its choices Build and Drop.
A task that never went alone gets none of these parts.

Every merge question has the same parts under its question (`merged`, criterion 6 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`), with a filter that leaves out his
own decisions: the options Lem took for him, then the approved criteria and the other decisions
taken for him, each in a closed fold.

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
TAKEN = "The other decisions taken for the owner"
NO_PICK = "Lem took no option for the owner."
NO_CRITERIA = "No criteria are on record."
NO_OTHER = "No other decision is on record."
NO_TAKEN = "No other decision was taken for the owner."
LEM = "lem"
OWNER = "owner"
# Who took the decisions each message leaves out of its other decisions: the plan's, Lem's picks
# only; a merge's, his own too.
type Names = tuple[str, ...]
PLAN: Names = (LEM,)
MERGE: Names = (LEM, OWNER)


def criterion_lines(one: Criterion) -> str:
    """One criterion: its number and sentence, and the steps of its case under it."""
    steps = (f"   {step}" for step in one.case)
    return "\n".join((f"{one.number}. {one.text}", *steps))


def others(record: Record, left_out: Names = PLAN) -> tuple[str, ...]:
    """The line of each decision of the record that none of `left_out` took: by default each
    one Lem did not take for the owner, his own too."""
    one_lab = merge_picks.one_lab_of(record)
    taken = (found for found in record.task.decisions if isinstance(found, Taken))
    return tuple(
        pr_decisions.line_of(found, one_lab)
        for found in taken
        if found.by not in left_out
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
    return (*picked(record), folded(OTHERS, others(record), NO_OTHER))


def merged(found: RowFacts) -> tuple[str, ...]:
    """The parts under every merge question, in their order: the options Lem took for the
    owner, the approved criteria, and the other decisions taken for him, not his own."""
    record = found.look.record
    taken = others(record, MERGE)
    return (*picked(record), folded(TAKEN, taken, NO_TAKEN))


def picked(record: Record) -> tuple[str, str]:
    """The options Lem took for the owner, open, then the approved criteria in a closed
    fold."""
    criteria = tuple(map(criterion_lines, record.task.criteria.criteria))
    return (
        part(PICKS, merge_picks.lines(record), NO_PICK),
        folded(CRITERIA, criteria, NO_CRITERIA),
    )
