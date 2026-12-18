"""How retention calls a task by age. A task is `open` until it landed, was answered or was
dropped. Its newest moment then makes it `young` after the cutoff and `old` otherwise.

`wipe.py` deletes an old task whole unless a live step still needs it. `KEPT` and `kept` let
`board/views/panel/folder_line.py` sort a task an older release folded to a small record. An
hour after cleanup with nothing new, `app/retention/` cuts a young ended task to the files
`model/retention/permitted.py` names.
"""

from typing import TYPE_CHECKING, Literal

from lem.records.journal.task import Summary

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.record import Record

type Call = Literal["open", "young", "old"]

ENDED = frozenset(("landed", "answered", "dropped"))
KEPT = frozenset(
    (
        "task.json",
        "sessions.jsonl",
        "session-acts.jsonl",
        "task.md",
        "criteria.md",
        "merge-review.md",
    )
)
LOCKS = ".lock"
EXPLAINERS = "explainer/"
EXPLAINER_KEPT = (".html", "/explainer.json")


def kept(name: str) -> bool:
    """Whether a file of the task's folder, by its path inside it, is of the small record."""
    if name.startswith(EXPLAINERS):
        return name.endswith(EXPLAINER_KEPT)
    return name in KEPT or (name.endswith(LOCKS) and "/" not in name)


def newest(record: Record) -> datetime:
    """The task's newest moment: its last change of status, and its journal's newest entry,
    whose summary counts by the newest moment it folded."""
    moments = [
        entry.last if isinstance(entry, Summary) else entry.at
        for entry in record.journal
    ]
    return max((record.task.since, *moments))


def call_of(record: Record, cutoff: datetime) -> Call:
    """What retention does with the task: nothing while it is open or young."""
    if record.task.status not in ENDED:
        return "open"
    return "old" if newest(record) <= cutoff else "young"
