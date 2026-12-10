"""`lem criteria approve SLUG --shown MARK --question ID --source WHERE`: the owner's yes to the
criteria's wait that question `ID` asks, and the approval, in one write
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer").

The write records his yes on the wait's question with where it came from (a page, the Inbox, the
terminal), the approval and the end of the wait, and each criteria's ask of that question
answered with its effects due (`answer_asks.py`); then those run. A question that is not the
wait that stands records nothing: answered Yes before, its receipt is printed again, with the
approval that ended its wait when the record names it exactly; else the answer is refused as one
to an older text. His yes typed in the session waits for his earlier answer in the Inbox, to a
criteria's ask it took (`app/asks/inbox_first.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import inbox_first
from lem.app.criteria import answer_asks, approve, where
from lem.app.decisions.writing import written
from lem.model.criteria import answered
from lem.records.base import Frozen
from lem.records.questions import Answer

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Source
    from lem.records.record import Record

SAID_YES = "yes"
TYPED = "typed"


class YesTaken(Frozen, frozen=True, kw_only=True):
    """The owner's yes as the command says it: the task, the wait's question, whether this
    call recorded it, the answer on record and where it came from, and the approval that ended
    the wait when the record names it."""

    task: str
    question: str
    recorded: bool
    answer: Answer | None = None
    came: str | None = None
    approval: int | None = None


def path_of(here: where.Here, asked: approve.Asked) -> Path:
    """The file the approval keeps: the one the call names, else the task's `criteria.md`."""
    return asked.path or here.sheet


def making(
    here: where.Here, asked: approve.Asked, given: tuple[str, Source], record: Record
) -> tuple[Change, YesTaken]:
    """His yes and the approval, for the record as it is; refused when the wait no longer
    stands."""
    question, came = given
    if not answered.standing(record.task, question):
        raise answered.older(record.task, question)
    change, approval = approve.make(here, asked, path_of(here, asked), record)
    said = YesTaken(
        task=here.slug,
        question=question,
        recorded=True,
        came=came,
        approval=approval.number,
    )
    return partial(answer_asks.with_asks, change, (question, came, "Yes")), said


def receipt(record: Record, question: str) -> YesTaken:
    """The receipt of a Yes to a question that is not the wait that stands: his Yes before,
    with the approval that ended its wait when the record names it; refused for any other."""
    task = record.task
    found = answered.on_record(task, question)
    answer = found.answer if found else None
    if found is None or answer is None or answer.option != SAID_YES:
        raise answered.older(task, question)
    return YesTaken(
        task=task.slug,
        question=question,
        recorded=False,
        answer=answer,
        came=answered.where_from(answer),
        approval=answered.ended_by(task, found),
    )


def taken(
    folder: Path,
    slug: str,
    asked: approve.Asked,
    given: tuple[str, Source],
    plannotator: Plannotator,
) -> YesTaken:
    """Record his yes to the question `given` names, from where it came; then run what the
    criteria's asks owe."""
    here = where.acting_of(folder, slug)
    if given[1] == TYPED:
        inbox_first.criteria_checked(here.read().task, given[0], plannotator)
    with here.held():
        if answered.standing(here.read().task, given[0]):
            made = partial(making, here, asked, given)
            said = written(here.workspace.state, slug, made)
        else:
            said = receipt(here.read(), given[0])
    on_record = f"the owner's yes is on record (approval {said.approval})"
    answer_asks.ran(here.workspace.state, slug, plannotator, on_record)
    return said
