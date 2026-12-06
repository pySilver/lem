"""What the owner's answer to the criteria's wait does to the criteria's asks, in the same write
as the answer (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer";
decision 7 of the plan's ladder): where it came from goes onto the wait's answer, and each ask
of that question that still waits is answered, with the withdrawal of its Inbox question and the
stop of its page due; then those run.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import due
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import criteria_asks
from lem.model.criteria import answered

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Source
    from lem.records.record import Record

# The wait's question, where his answer came from, and his answer in a few words.
type Given = tuple[str, Source, str]


def came_set(record: Record, question: str, came: Source) -> Record:
    """The record with where his answer to `question` came from on that answer."""
    found = answered.on_record(record.task, question)
    if found is None or found.answer is None:
        return record
    said = replace(found, answer=replace(found.answer, came=came))
    kept = [said if one.id == question else one for one in record.task.questions]
    return replace(record, task=replace(record.task, questions=tuple(kept)))


def with_asks(change: Change, given: Given, current: Record) -> Record:
    """The record after `change`, which recorded his answer, with where it came from on it and
    each criteria's ask of its question answered."""
    question, came, words = given
    after = came_set(change(current), question, came)
    task = criteria_asks.answered(after.task, question, (came, words), clock.now())
    return replace(after, task=task)


def with_wait(change: Change, words: tuple[Source, str], current: Record) -> Record:
    """`with_asks` for his answer to the criteria's wait that stands in `current`, which the
    command names by no question; the record after `change` alone when nothing waits."""
    question = criteria_asks.standing(current.task)
    if question is None:
        return change(current)
    came, said = words
    return with_asks(change, (question, came, said), current)


def ran(state: Path, slug: str, plannotator: Plannotator, on_record: str) -> None:
    """Run each effect the task's asks owe, the criteria's asks' among them; refused, with what
    is on record and each effect that failed, when one fails."""
    failed = due.ran(state, slug, plannotator)
    if not failed:
        return
    why = "; ".join(failed)
    raise Refusal(
        "ask-effect-due",
        f"{on_record}, and an effect the task's questions owe did not run and stays due: {why}",
        f"once the Inbox runs (lem doctor), lem ask show {slug} runs it again",
    )
