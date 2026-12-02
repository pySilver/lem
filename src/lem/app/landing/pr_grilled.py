"""The grilling of the criteria before the owner's yes, as lines of the pull request's checks:
each agent's line, each obstacle with the agents that named it, and the short view, as the
owner's page showed them (`stages/interview.md`, step 6). A task with no grilling on record (the
fast track, a complete request, a night task, a task of Lem 0.4.8) has none of these lines.
"""

from typing import TYPE_CHECKING

from lem.model.criteria import grill_lines

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.records.record import Record

HEAD = "- the criteria were grilled against the code before the owner's yes:"


def grilled(record: Record) -> Lines:
    """The lines of the grilling, against the criteria of the newest approval."""
    task = record.task
    if task.criteria.grilling is None:
        return ()
    told = grill_lines.told(task, grill_lines.approved_marks(task))
    obstacles = (f"obstacle: {line}" for line in told.obstacles)
    said = (*told.checks, *obstacles, *told.view)
    return (HEAD, *(f"  - {line}" for line in said))
