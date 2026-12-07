"""The Markdown of the criteria's ask (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The
criteria answer"; criterion 2): a first heading of its own, the parts above the criteria
(`criteria_above.py`: why the request is not his own sentence, his note, the personas' read or
its skip, the session's part, a change's pairs and loads, his directions), the criteria whole
as the Inbox draws them (`model/criteria/unblocked.py`), their grilling, and one question under
them with Yes and No, which the Inbox gives a box for his note: the question is always last. It
carries no
`Recommended:` line: the yes is his to give, and Lem guesses none for him.

The ask is bound to the criteria's wait that stands, by the id of its question, with the mark of
the bytes it shows. Its kind comes from the criteria's `Size:` line: a line for the fast track's
one criterion, a page for the standard track's set. An older criteria's ask that still waits when
the criteria are asked again is withdrawn: its question no longer applies, and the newer ask
follows in the same thread.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import kept, made, owed, waits
from lem.model.criteria import waits as criteria_waits
from lem.model.criteria.unblocked import unblocked
from lem.records.asks import CriteriaWait

if TYPE_CHECKING:
    from lem.records.approvals import Size
    from lem.records.asks import Ask, Kind
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Task

REPLACED = "These criteria are asked again: a newer question follows in this thread."


def question_of(slug: str) -> str:
    """The question under the criteria."""
    return f"Approve the criteria of {slug}?"


def text_of(
    slug: str, criteria: str, grilled: str | None, above: str | None = None
) -> str:
    """The ask's Markdown: its heading, the parts `above` the criteria, the criteria `criteria`
    as they stand in `criteria.md`, their grilling, and the question with Yes and No."""
    question = "\n".join(
        (":::question", question_of(slug), "", "- [ ] Yes", "- [ ] No", ":::")
    )
    parts = (
        f"# The criteria of {slug}",
        unblocked(above) if above else None,
        unblocked(criteria).rstrip("\n"),
        grilled,
        question,
    )
    said = "\n\n".join(part for part in parts if part)
    return f"{said}\n"


def copy_of(criteria: str) -> str:
    """The copy of the criteria the ask attaches: the same lines, each line that would open a
    block of the Inbox changed, so that the copy opens none."""
    return unblocked(criteria)


def withdrawn(ask: Ask, now: Moment) -> Ask:
    """An older criteria's ask withdrawn, its withdrawal in the Inbox and the stop of its page
    due."""
    return owed.settled(ask, "withdrawn", (REPLACED, "replaced"), now)


def wait_of(task: Task, shown: str) -> CriteriaWait:
    """The criteria's wait that stands, with the mark `shown` of the bytes the ask shows;
    refused when the criteria wait for nothing, or when an ask of the same wait and bytes still
    waits."""
    hold = criteria_waits.hold_of(task)
    if hold is None:
        raise Refusal(
            "not-waiting",
            f"the criteria of {task.slug} wait for nothing",
            "the criteria's ask is put while the interview's criteria, or a wait of the "
            "criteria, are held for the owner's yes",
        )
    wait = CriteriaWait(question=waits.wait_id(task, hold), shown=shown)
    waiting = [one for one in task.asks if made.waiting(one)]
    same = [one.id for one in waiting if one.criteria == wait]
    if same:
        raise Refusal(
            "asked",
            f"the ask {same[0]} of {task.slug} already asks these criteria",
            f"lem ask show {task.slug} says where it waits",
        )
    return wait


def kind_of(size: Size) -> Kind:
    """A line for the fast track's one criterion, a page for the standard track's set."""
    return "line" if size == "small" else "page"


def kept_with(record: Record, ask: Ask) -> Record:
    """The record with `ask` kept, and each older criteria's ask that still waits withdrawn,
    its withdrawal due."""
    older = [one for one in record.task.asks if one.criteria]
    for one in filter(made.waiting, older):
        record = kept.kept(record, withdrawn(one, ask.asked))
    return kept.kept(record, ask)
