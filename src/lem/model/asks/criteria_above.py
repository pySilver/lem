"""What Lem writes inside the criteria's question, the read whose doubts need cards, and his
directions (criteria 1, 2 and 10 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).

Inside the question's block, under its first line, stand Lem's proposal of the parts when the
criteria come in groups under the headings of a feature's parts (criterion 1 of
`docs/plans/2026-12-09-lem-proposes-the-split.md`: "This is large: three parts, each its own pull
request into one branch", and how to keep the work whole), and none for flat criteria (its criterion
2); the line that says why the request is not his own sentence, with its source, when it is not;
Lem's line that a note naming a criterion is a No; and, when the criteria are asked again after his
No, his note quoted: they are part of the question, as the merge's question carries its context
(`addons/inbox/body.py` `question`).

`doubted` gives the newest read of this text while it flagged a criterion or the families split:
the read whose doubts the session's cards take up (`criteria_needs.py`). His directions stand in
a closed fold.
"""

import re
from typing import TYPE_CHECKING

from lem.model.asks import criteria_said
from lem.model.asks.number_words import word_of
from lem.model.criteria import skip
from lem.model.criteria.unblocked import unblocked

if TYPE_CHECKING:
    from lem.records.approvals import PersonaRead
    from lem.records.criterion import Criterion
    from lem.records.task import Task

FIRST_HEADING = re.compile(r"\A# \S[^\n]*\n*")
LEMS = (
    "A note that names a criterion is a No: Lem changes that criterion when the note asks for a "
    'change ("3b"), keeps the criteria as they are when it asks for none ("why 60?"), and asks '
    "again either way."
)

# Lem's proposal of the parts: its first line, by the count of the parts, and the line under it.
LARGE = "This is large: {count} {parts}, {each} pull request into one branch."
WHOLE = (
    "The branch goes to the project's base in one pull request at the end. Note One pull "
    "request to keep it whole."
)


def proposal_of(criteria: tuple[Criterion, ...]) -> str | None:
    """Lem's proposal of the parts when `criteria` come under the headings of a feature's
    parts, its count in words up to ten; None when no criterion belongs to a part."""
    parts = {criterion.part for criterion in criteria if criterion.part is not None}
    if not parts:
        return None
    count = len(parts)
    large = LARGE.format(
        count=word_of(count),
        parts="parts" if count > 1 else "part",
        each="each its own" if count > 1 else "its own",
    )
    return f"{large}\n\n{WHOLE}"


def doubted(task: Task) -> PersonaRead | None:
    """The newest read of this text when it flagged a criterion or the families split, or
    None: the read whose doubts the session's cards take up."""
    read = criteria_said.newest(task)
    if task.criteria.skip == skip.SKIPPED or read is None:
        return None
    if len(task.criteria.changed) > read.changes:
        return None
    return read if read.flagged or read.split else None


def source_of(task: Task) -> str | None:
    """The request's source that the record of `task` holds: its backlog item by its path, its
    ticket by its id with the repository of a GitHub issue, or both; None when it holds neither."""
    sources = []
    if task.backlog_item:
        sources.append(f"the backlog item `{task.backlog_item}`")
    ticket = task.ticket
    if ticket is not None and ticket.tracker == "linear":
        sources.append(f"the Linear ticket `{ticket.id}`")
    elif ticket is not None:
        repo = f" of `{ticket.repo}`" if ticket.repo else ""
        sources.append(f"the GitHub issue `{ticket.id}`{repo}")
    return " and ".join(sources) or None


def why_of(task: Task, other: str | None) -> str | None:
    """The line that says why the request of `task` is not the owner's own sentence: the
    reason `other` (`app/criteria/mode.py`, `not_his`) and the request's source the record
    holds; it names no writer, since the record holds none. None when the request is his."""
    if other is None:
        return None
    source = source_of(task)
    named = f"; its source is {source}" if source else ""
    return f"This task is not the owner's own request: {other}{named}."


def inside_of(
    task: Task, other: str | None = None, criteria: tuple[Criterion, ...] = ()
) -> str:
    """What stands inside the question's block under its first line: Lem's proposal of the
    parts of `criteria`, the line of `why_of` for the reason `other`, Lem's line, then his note
    quoted when the criteria are asked again, each line that would open a block unblocked."""
    parts = (
        proposal_of(criteria),
        why_of(task, other),
        LEMS,
        criteria_said.note_of(task),
    )
    return unblocked("\n\n".join(part for part in parts if part))


def directions_of(text: str | None) -> str | None:
    """His directions as the fold shows them, the file's first heading left out; None when
    the file is absent or blank."""
    if text is None or not text.strip():
        return None
    body = FIRST_HEADING.sub("", text.strip("\n"), count=1)
    return body.strip("\n") or None
