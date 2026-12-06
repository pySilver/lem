"""`lem criteria approve`: keep the criteria that were approved, word for word, with their mark
and a number of their own (`criteria.cmd_approve` on `main`).

The owner's yes approves FILE as it is, or, with `--shown`, the bytes his page showed and nothing
else; after a change of the criteria, his yes approves only the bytes the change put to him,
with or without `--shown`. `--small` is Lem's approval of a fast-track task's one criterion in
his name, from the task's `criteria.md`; his yes is refused while the text does not show a
persona's rewrite on record that binds it (`stopped.rewrites_shown`), so he never approves a
text the record does not match; `--read` the lead's freeze of the plan's criteria after
a clear read; `--alone` an approval without him, of a night's task or of one that goes alone now
by the owner's word on it or his "busy" (`model/criteria/alone_approval.py`), which reads his word
on the machine from Lem's home folder. His yes typed in the terminal answers, in the same write,
each criteria's ask of the wait it ends, as `--question` does (`answer_asks.with_wait`), so the
page of those criteria that runs closes; `typed_yes.py` then runs what those asks owe
(`docs/plans/2026-12-05-one-question-one-place.md`, task 2).
"""

from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.criteria import answer_asks, mode, show, stopped, texts, where
from lem.app.decisions.writing import Change, written
from lem.app.tasks import alone_read
from lem.kernel import clock
from lem.model.criteria import approve, digest
from lem.model.criteria.read import sheet_of

if TYPE_CHECKING:
    from lem.records.approvals import Approval, ApprovedBy
    from lem.records.record import Record

THE_CRITERIA = "the criteria approved"


@dataclass(frozen=True, kw_only=True, slots=True)
class Asked:
    """An approval as the command asks it: by whom, the file (None: the task's own), and the
    mark of the bytes his page showed."""

    by: ApprovedBy
    path: Path | None = None
    shown: str | None = None


def make(
    here: where.Here, asked: Asked, path: Path, record: Record
) -> tuple[Change, Approval]:
    """The approval of the file `path` for the record as it is, and what it approves."""
    raw = texts.bytes_of(path, THE_CRITERIA)
    if asked.by == "owner":
        stopped.rewrites_shown(record.task, texts.text_of(raw, path), path.name)
    stopped.unmoved(here, record, raw, path)
    mark = stopped.page_mark(record, asked.by)
    stopped.unchanged_since(path, raw, asked.shown, mark)
    approving = approve.Asked(
        by=asked.by,
        sheet=sheet_of(texts.text_of(raw, path), path.name),
        other=mode.not_his(record),
        plan=asked.by in {"read", "alone"},
        shown=digest.shown(raw),
    )
    now = clock.now()
    change = partial(approve.approved, asked=approving, now=now, busy=alone_read.word())
    return change, approve.approval_of(record.task, approving, now)


def answered(
    here: where.Here, asked: Asked, path: Path, record: Record
) -> tuple[Change, Approval]:
    """`make`; for his yes, with each criteria's ask of the wait it ends answered in the same
    write, as typed in the terminal."""
    change, approval = make(here, asked, path, record)
    if asked.by == "owner":
        change = partial(answer_asks.with_wait, change, ("typed", "Yes"))
    return change, approval


def approved(folder: Path, slug: str, asked: Asked) -> Approval:
    """Approve the criteria of `asked` for the task `slug`."""
    here = where.acting_of(folder, slug)
    path = asked.path
    if asked.by == "read":
        path = Path(show.shown_of(here, here.read()).plan)
    elif path is None:
        path = here.sheet
    with here.held():
        return written(here.workspace.state, slug, partial(answered, here, asked, path))
