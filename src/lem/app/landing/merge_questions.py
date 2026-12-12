"""The merge agent's questions of "Check your read" on the owner's explainer page of the read's tip
(`model/landing/read_questions.py`), put there by `lem land merge-review` before the record write
that lets the board's server send his merge question.

The page gets the fold only when the read calls him by the test his merge question goes by,
`model/owner/merges.owner_called`, read on the record as it will be written and with the merge
basis the server reads, and only when the read has pairs; a read of the same tip after which no
read calls him removes the fold of an earlier one, and a read after which an earlier read of the
tip still calls him leaves the page as it is. A tip with no page gets nothing, and nothing
refuses or fails for the fold: a page that cannot be read or written, or a look that cannot be
taken, leaves the page as it is, and a page's bytes that are no UTF-8 go back as they were.
"""

import os
from typing import TYPE_CHECKING

from lem.app.landing import explainer_files
from lem.app.owner import merge_bases, merge_look
from lem.app.sessions.here import Here
from lem.kernel import files, paths
from lem.kernel.errors import Fault, Refusal
from lem.model.landing import read_questions
from lem.model.owner import merges
from lem.store import survey

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record


def called_of(context: Context, record: Record) -> MergeRead | None:
    """The read that calls the owner on `record`, the record as it will be written: the read
    whose tip his merge question and its page are of."""
    here = Here(
        where=context.workspace, ports=context.ports, home=paths.home(os.environ)
    )
    loaded = merge_look.loaded_of(here)
    slug = record.task.slug
    records = tuple(
        record if one.task.slug == slug else one
        for one in survey.records(context.workspace.state).readable
    )
    bases = merge_bases.gathered(
        here, loaded.settings.branch, records, own_land=loaded.own_land
    )
    return merges.owner_called(merge_look.look(record, bases.for_task(record)))


def shown_of(
    called: MergeRead | None, read: MergeRead, pairs: read_questions.Questions
) -> read_questions.Questions | None:
    """The pairs the page of the tip of `read` shows after it: its own, when it is the read
    `called` that calls the owner; none, when no read of its tip calls him; None, the page as
    it is, while an earlier read of its tip still calls him."""
    if called is None or called.tip != read.tip:
        return ()
    return pairs if called.at == read.at else None


def edited(
    context: Context, record: Record, read: MergeRead, pairs: read_questions.Questions
) -> bool:
    """Put the pairs the page of the read's tip shows on it, or take an earlier fold off;
    whether the page changed."""
    path = explainer_files.page_path(context.folder, read.tip)
    if not path.is_file():
        return False
    page = path.read_bytes().decode("utf-8", "surrogateescape")
    if not pairs and read_questions.START not in page:
        return False
    shown = shown_of(called_of(context, record), read, pairs)
    if shown is None:
        return False
    changed = read_questions.revised(page, shown)
    if changed == page:
        return False
    files.write_whole(path, changed.encode("utf-8", "surrogateescape"))
    return True


def written(
    context: Context, record: Record, read: MergeRead, pairs: read_questions.Questions
) -> bool:
    """`edited`, which never refuses: False when the page or the look cannot be read, or the
    page cannot be written."""
    try:
        return edited(context, record, read, pairs)
    except OSError, Refusal, Fault:
        return False
