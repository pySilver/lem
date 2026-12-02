"""`lem criteria approve`: keep the criteria that were approved, word for word, with their mark
and a number of their own (`criteria.cmd_approve` on `main`).

The owner's yes approves FILE as it is, or, with `--shown`, the bytes his page showed and nothing
else; after a change of the criteria, his yes approves only the bytes the change put to him,
with or without `--shown`. With `--words`, a change he worded himself (his typed note, or the
option he picked on a page) approves FILE, the criteria the session wrote from those words and
nothing more: no page showed that text, so no mark of a page binds it, and his words are kept.
`--small` is Lem's approval of a fast-track task's one criterion in his name, from the task's
`criteria.md`; `--read` the lead's freeze of the plan's criteria after a clear read; `--alone`
an approval of a night's task without him.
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
from lem.model.decisions.words import spaced

if TYPE_CHECKING:
    from lem.records.approvals import Approval, ApprovedBy
    from lem.records.record import Record

THE_CRITERIA = "the criteria approved"


@dataclass(frozen=True, kw_only=True, slots=True)
class Asked:
    """An approval as the command asks it: by whom, the file (None: the task's own), the mark
    of the bytes his page showed, and his words when a change he worded himself approves the
    file."""

    by: ApprovedBy
    path: Path | None = None
    shown: str | None = None
    words: str | None = None


def make(
    here: where.Here, asked: Asked, path: Path, record: Record
) -> tuple[Change, Approval]:
    """The approval of the file `path` for the record as it is, and what it approves."""
    raw = texts.bytes_of(path, THE_CRITERIA)
    if asked.words is None:
        stopped.unmoved(here, record, raw, path)
        mark = stopped.page_mark(record, asked.by)
        stopped.unchanged_since(path, raw, asked.shown, mark)
    approving = approve.Asked(
        by=asked.by,
        sheet=sheet_of(texts.text_of(raw, path), path.name),
        other=mode.not_his(record),
        plan=asked.by in {"read", "alone"},
        shown=digest.shown(raw),
        words=None if asked.words is None else spaced(asked.words),
    )
    now = clock.now()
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
        return written(here.workspace.state, slug, partial(make, here, asked, path))
