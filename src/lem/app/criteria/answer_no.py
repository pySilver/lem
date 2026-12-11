"""`lem criteria change SLUG --typed --words NOTE --question ID --source WHERE`: the owner's No to
the criteria's wait that question `ID` asks, with his note and where it came from, in one write
with what the criteria's asks of that question owe
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer"; decision 7 of the
plan's ladder).

It is `lem criteria change --typed` (`typed.py`) bound to the question: a question that is not the
wait that stands records nothing and is refused as an answer to an older text, with the answer on
record and where it came from. His No typed in the session waits for his earlier answer in the
Inbox, to a criteria's ask it took (`app/asks/inbox_first.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import inbox_first
from lem.app.criteria import answer_asks, typed, where
from lem.app.decisions.writing import written
from lem.kernel.errors import Refusal
from lem.model.criteria import answered

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Source
    from lem.records.record import Record

TYPED = "typed"


def making(
    here: where.Here, words: str, given: tuple[str, Source], record: Record
) -> tuple[Change, typed.Answered]:
    """His No, for the record as it is; refused when the wait no longer stands."""
    question, came = given
    if not answered.standing(record.task, question):
        raise answered.older(record.task, question)
    change, said = typed.answering(here, words, record)
    if not said.recorded:
        return change, said
    return partial(
        answer_asks.with_asks, change, (question, came, f"No: {words}")
    ), said


def taken(
    folder: Path,
    slug: str,
    words: str,
    given: tuple[str, Source],
    plannotator: Plannotator,
) -> typed.Answered:
    """Record his No with his note to the question `given` names, from where it came; then
    run what the criteria's asks owe."""
    note = " ".join(words.split())
    if not note:
        raise Refusal(
            "no-words",
            "--typed needs --words",
            "--words: his note, what the criteria say",
        )
    here = where.acting_of(folder, slug)
    if given[1] == TYPED:
        inbox_first.criteria_checked(here.read().task, given[0], plannotator)
    with here.held():
        said = written(here.workspace.state, slug, partial(making, here, note, given))
    answer_asks.ran(
        here.workspace.state, slug, plannotator, "the owner's No is on record"
    )
    return said
