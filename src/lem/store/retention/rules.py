"""How retention calls a task by its age, and the small record that a release before kept of an
old ended task (the design's part 3, "Retention"; `project.task_calls` and
`artifacts.SMALL_RECORD` on `main`).

A task is `open` until it landed, was answered or was dropped; an ended one is `young` while
its newest moment is after the cutoff, and `old` after it. A release before kept an old task to
its small record:
`task.json`, whose journal becomes one summary entry (`fold.py`) and whose citations of the
files that go are cleared, its sessions (`sessions.jsonl`, so that Done and the token totals
still count, and Lem's acts on them, so that no duty wakes it again), its request (`task.md`;
the owner's words are the record's `ask`), its criteria (`criteria.md`) and its merge review
(`merge-review.md`), which its tab Artifacts shows, its locks, and its explainer pages: each
`.html` and `explainer.json` under `explainer/`, so the board's list and the paths in a pull
request still open (the owner, 2026-12-07: "Visual explainer documents should be preserved in
tasks"). Every other file of its folder goes.

This release deletes an old task whole, unless a live step still needs it (`wipe.py`, the
owner's ruling of 2026-12-13), and a task that a live step keeps stays whole. `KEPT` and `kept`
stay for the one reader that sorts the files of a task a release before folded
(`board/views/panel/folder_line.py`), whose record still reads. A young ended task is cut before
`state.keep_days`, one hour after its cleanup with nothing new, to its permitted files
(`model/retention/permitted.py`, which `app/retention/` applies).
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
