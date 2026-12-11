"""`lem criteria change SLUG --typed --words NOTE --question ID --source WHERE [--shown MARK]`: the
owner's No to the criteria's wait that question `ID` asks, with his note and where it came from,
in one write with what the criteria's asks of that question owe
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer"; decision 7 of the
plan's ladder).

It is `lem criteria change --typed` (`typed.py`) bound to the question: a question that is not the
wait that stands records nothing and is refused as an answer to an older text, with the answer on
record and where it came from. With `--shown MARK`, the mark of the criteria his page showed, a
No to a `criteria.md` whose bytes changed since is refused as his yes is (`stopped.unchanged_since`;
Lem's read O7a, which the owner approved, in the task visual-pages-for-criteria-and-questions); a
command with no mark records his No as before. His No typed in the session waits for his earlier
answer in the Inbox, to a criteria's ask it took (`app/asks/inbox_first.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import inbox_first
from lem.app.criteria import answer_asks, approve, stopped, texts, typed, where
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
# The question his No answers and where it came from, then the mark of the bytes his page
# showed, which a caller of the release before leaves out.
type Given = tuple[str, Source] | tuple[str, Source, str | None]


def shown_of(given: Given) -> str | None:
    """The mark of the bytes his page showed, None when the caller gave none."""
    match given:
        case (_, _, shown):
            return shown
        case _:
            return None


def unchanged(here: where.Here, shown: str | None, record: Record) -> None:
    """Refuse his No to the task's `criteria.md` when its bytes are not those his page showed,
    by the check of his yes (`approve.make`); nothing to check with no mark."""
    if shown is None:
        return
    raw = texts.bytes_of(here.sheet, approve.THE_CRITERIA)
    mark = stopped.page_mark(record, "owner")
    stopped.unchanged_since(here.sheet, raw, shown, mark)


def making(
    here: where.Here, words: str, given: Given, record: Record
) -> tuple[Change, typed.Answered]:
    """His No, for the record as it is; refused when the wait no longer stands, or when the
    criteria changed since his page showed them."""
    question, came = given[0], given[1]
    if not answered.standing(record.task, question):
        raise answered.older(record.task, question)
    unchanged(here, shown_of(given), record)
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
    given: Given,
    plannotator: Plannotator,
) -> typed.Answered:
    """Record his No with his note to the question `given` names, from where it came, checked
    against the mark of his page when `given` holds one; then run what the criteria's asks
    owe."""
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
