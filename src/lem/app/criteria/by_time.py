"""The criteria page's own waiter approves the criteria without the owner by his rule of a pick
by time (`model/owner/pick_criteria.py`): after its look for his act, its check of his quiet
and its claim of the page (`app/asking/by_time.py`), in one write of the task's record under
the criteria's lock, the approval without him (`alone`) of `criteria.md` as it is, and the end
of the page as closed by Lem at the same moment, by which `lem ask` tells the page's end from
the owner's (`pick_criteria.approval_of`). A write that is refused (his yes or his No came
first, the file moved since the read) writes nothing, and the caller closes the page, so that
its session asks again.

The waiter approves only the text the personas read: the mark of the criteria of `criteria.md`
must be the passed read's (`read_it`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asking import ends, keys, receipts
from lem.app.criteria import approve, marks, where
from lem.app.decisions.writing import Change, written
from lem.kernel.errors import Refusal
from lem.model.owner import criteria_page, pick, pick_criteria
from lem.records.questions import Answer, Question

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.approvals import Approval
    from lem.records.record import Record

ASKED = approve.Asked(by="alone", by_time=True)


def read_it(folder: Path, record: Record) -> bool:
    """Whether the read that passed read the criteria of `criteria.md` in the task's folder
    `folder` as they are now."""
    read = criteria_page.passed(record.task)
    mark = None if read is None else read.digest
    return mark is not None and mark == marks.of_file(folder / where.NAME)


def due(
    folder: Path,
    record: Record,
    asked: Question,
    when: tuple[pick.Rule, datetime, datetime],
) -> bool:
    """Whether the card `asked` of the task in `folder` is the criteria page that the rule
    approves now, and the read that passed read `criteria.md` as it is; `when` is the rule, the
    moment the owner's settings were last written, and now."""
    rule, since, now = when
    page = pick_criteria.due(rule, record, asked, since, now)
    return page and read_it(folder, record)


def approved(folder: Path, asked: Question, now: datetime) -> bool:
    """Approve the criteria of the task in `folder` without the owner and close their page
    `asked`, in one write; whether that write was made."""
    here = where.here_of(folder, folder.name)
    page = asked.id.removeprefix("card:")
    at = receipts.kept(keys.copies(folder, page), now, {"status": "closed"})
    try:
        with here.held():
            written(here.workspace.state, here.slug, partial(made, here, asked, at))
    except Refusal:
        return False
    return True


def made(
    here: where.Here, asked: Question, at: datetime, record: Record
) -> tuple[Change, Approval]:
    """The approval without him at `at` and the page's end at the same moment, for the record
    as it is; refused when the page may no longer be approved by time, or the read did not
    read `criteria.md` as it is."""
    same = [one for one in record.task.questions if one.id == asked.id]
    if not same or not criteria_page.page(record, same[0]):
        raise Refusal(
            "pick-late",
            f"{asked.id} of {here.slug} may no longer be approved by time",
            "the criteria wait for the owner",
        )
    if not read_it(here.folder, record):
        raise Refusal(
            "not-read",
            f"the personas' read of {here.slug} did not read criteria.md as it is",
            "the criteria wait for the owner",
        )
    approving, approval = approve.make(here, ASKED, here.sheet, record, at)
    return partial(closed_with, approving, asked, at), approval


def closed_with(
    approving: Change, asked: Question, at: datetime, record: Record
) -> Record:
    """The record with the approval and the page closed by Lem, with its journal line."""
    end = Answer(option="closed", label="The answer", source="session", at=at)
    return ends.applied(approving(record), asked, end)
