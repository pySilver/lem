"""`lem criteria approve`: keep the criteria that were approved, word for word, with their mark
and a number of their own (`criteria.cmd_approve` on `main`).

The owner's yes approves FILE as it is, or, with `--shown`, the bytes his page showed and nothing
else; after a change of the criteria, his yes approves only the bytes the change put to him,
with or without `--shown`. `--small` is Lem's approval of a fast-track task's one criterion in
his name, from the task's `criteria.md`; `--read` the lead's freeze of the plan's criteria after
a clear read; `--alone` an approval of a night's task without him. The criteria page's own
waiter approves without him by his rule of a pick by time (`app/criteria/by_time.py`).
"""

from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.criteria import mode, show, stopped, texts, where
from lem.app.decisions.writing import Change, written
from lem.kernel import clock
from lem.model.criteria import approve, digest
from lem.model.criteria.read import sheet_of

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.approvals import Approval, ApprovedBy
    from lem.records.record import Record

THE_CRITERIA = "the criteria approved"


@dataclass(frozen=True, kw_only=True, slots=True)
class Asked:
    """An approval as the command asks it: by whom, the file (None: the task's own), the
    mark of the bytes his page showed, and whether it is made without him by his rule of a
    pick by time (`by_time.py`), which no command asks."""

    by: ApprovedBy
    path: Path | None = None
    shown: str | None = None
    by_time: bool = False


def make(
    here: where.Here, asked: Asked, path: Path, record: Record, now: datetime
) -> tuple[Change, Approval]:
    """The approval of the file `path` for the record as it is, made at `now`, and what it
    approves."""
    raw = texts.bytes_of(path, THE_CRITERIA)
    stopped.unmoved(here, record, raw, path)
    mark = stopped.page_mark(record, asked.by)
    stopped.unchanged_since(path, raw, asked.shown, mark)
    approving = approve.Asked(
        by=asked.by,
        sheet=sheet_of(texts.text_of(raw, path), path.name),
        alone=asked.by_time or mode.alone(record),
        other=mode.not_his(record),
        plan=asked.by in {"read", "alone"},
        shown=digest.shown(raw),
    )
    change = partial(approve.approved, asked=approving, now=now)
    return change, approve.approval_of(record.task, approving, now)


def approved(folder: Path, slug: str, asked: Asked) -> Approval:
    """Approve the criteria of `asked` for the task `slug`."""
    here = where.here_of(folder, slug)
    path = asked.path
    if asked.by == "read":
        path = Path(show.shown_of(here, here.read()).plan)
    elif path is None:
        path = here.sheet
    with here.held():
        made = partial(make, here, asked, path, now=clock.now())
        return written(here.workspace.state, slug, made)
