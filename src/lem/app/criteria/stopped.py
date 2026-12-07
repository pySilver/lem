"""A change of the criteria that stopped between its record and its file: the record asks his
yes to the new text, and `criteria.md` still holds the text before (`kept_before` on `main`).
Running the change again with the same file ends it; until then nothing approves the file, and
nothing asks again. A persona's rewrite that stopped the same way leaves criteria that do not
show it: the criteria's ask and every approval refuse them until the rewrite runs again. And his
yes to a text his page showed: the bytes approved are the ones of the mark the page gave, and of
the mark the change on record asked him about, with or without `--shown`."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import digest, rewrite_taken, rewrites, waits
from lem.model.criteria.read import sheet_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.criteria.where import Here
    from lem.records.approvals import ApprovedBy
    from lem.records.record import Record
    from lem.records.task import Task


def unmoved(here: Here, record: Record, raw: bytes, path: Path) -> None:
    """Refuse the yes to the task's `criteria.md` while a change of it stopped between its
    record and its file: the wait that stands shows other bytes."""
    question = waits.question_of(record.task)
    shows = question.digest if question else None
    if path != here.sheet or shows is None:
        return
    if shows == digest.shown(raw):
        return
    raise Refusal(
        "changed-meanwhile",
        f"{path.name} is not the text the wait of {here.slug} shows",
        f'lem criteria change {here.slug} --file FILE --words "HIS NOTE" again with the same '
        "file ends the change; then put the criteria to him again",
    )


def rewrites_shown(task: Task, text: str, name: str) -> None:
    """Refuse the criteria `text`, of the file `name`, that do not show a persona's rewrite
    that binds them (`model/criteria/rewrites.py`): a rewrite that stopped between its record
    and its file, which the page would not show and an approval, his or Lem's, would approve
    without it (decision 22 of the task decision-pages-put-the-decision-first)."""
    if not rewrites.binding(task):
        return
    found = rewrite_taken.unshown(task, sheet_of(text, name).criteria)
    if found is None:
        return
    raise Refusal(
        "rewrite-stopped",
        f"criterion {found.number} of {task.slug} does not say the rewrite of {found.by} on "
        f"record: {found.now!r}",
        f'lem criteria rewrite {task.slug} --number {found.number} --was "{found.was}" --now '
        f'"{found.now}" --by "{found.by}" again ends it; then put the criteria to him',
    )


def page_mark(record: Record, by: ApprovedBy) -> str | None:
    """The mark of the text the change on record put to the owner, for an approval that is
    his own word (his yes in the session or in his Inbox); None for another approver,
    whom the owner's page did not ask: in a night's task the ladder may settle a flagged
    criterion in the file before `--alone` (`stages/ladder.md`)."""
    question = waits.question_of(record.task)
    return question.digest if question is not None and by == "owner" else None


def unchanged_since(
    path: Path, raw: bytes, shown: str | None, asked: str | None
) -> None:
    """Refuse a file whose bytes are not the ones the owner's page showed: the mark `shown`
    the page gave, and the mark `asked` of the change on record (`page_mark`), with or without
    `shown`. A full read of 2026-12-01 found that his yes with no `--shown` approved a text
    edited after the change asked about it."""
    marks = (mark for mark in (shown, asked) if mark is not None)
    differs = [mark for mark in marks if mark != digest.shown(raw)]
    if not differs:
        return
    raise Refusal(
        "shown-changed",
        f"{path.name} changed since the page showed it (the page showed {differs[0]}): "
        "nothing was approved",
        "read the criteria again, then approve",
    )
