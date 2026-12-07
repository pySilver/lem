"""A task with every step of the progress, beside the afternoon: a bug on the standard track whose
investigation found its cause, in Build at task 2 of 3, so that its Progress card draws eight
steps.

No task of the afternoon has all eight, and one added there would move the counts that the views'
cases pin; the cases of the Progress card (`tests/browser/test_progress_column.py`) lay it beside
the afternoon instead.
"""

from typing import TYPE_CHECKING

from fixtures.board import beside
from fixtures.board.make import journal, marks, moved, ran, record
from fixtures.board.moments import ago
from lem.records.task import Shape, Task
from lem.records.work import Investigation, Plan
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "export-misses-the-last-day"
SPANS = (
    ran("investigation", 95.5, 80),
    ran("lead", 70),
    ran("task", 60.5, 31, job="task 1 of 3"),
    ran("task", 30.5, job="task 2 of 3"),
)
EIGHT_STEPS = record(
    Task(
        slug=SLUG,
        ask="The monthly export misses the orders of the month's last day",
        opened=ago(96.5),
        status="building",
        since=ago(70),
        branch=f"fix/{SLUG}",
        shape=Shape(
            type="fix",
            why="the ask says the export misses a day",
            track="full",
            then="investigation",
        ),
        lead="builder",
        investigation=Investigation(kind="fix", found="bug", call="full"),
        plan=Plan(path=f"docs/plans/2026-11-25-{SLUG}.md", tasks=3),
        spans=SPANS,
    ),
    None,
    journal(
        moved(96, "building", "an investigator reproduces the bug and finds its cause"),
        *marks(SPANS),
        moved(70, "building", "lead: builder"),
        moved(62, "building", "plan committed, 3 tasks"),
    ),
)


def lay(folder: Path) -> Path:
    """The afternoon, and beside it the task with every step. Gives the checkout."""
    checkout = beside.lay(folder)
    tasks.create(places.state_of(checkout), EIGHT_STEPS)
    return checkout
