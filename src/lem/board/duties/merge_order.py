"""Read each task's base before the server picks its next merge: the front of the merge line
alone while a task holds it, else a passed run on the current base first."""

from typing import TYPE_CHECKING

from lem.model.landing import merge_recheck

if TYPE_CHECKING:
    from lem.app.owner.merge_bases import Bases
    from lem.records.base import Slug
    from lem.records.record import Record


def ordered(
    bases: Bases, records: tuple[Record, ...], holder: Slug | None = None
) -> tuple[Record, ...]:
    """The task at the front of the merge line alone, while one holds it (`holder`); else
    every task, the existing order kept within each group of passed or stale checks."""
    if holder is not None:
        return tuple(record for record in records if record.task.slug == holder)
    return tuple(
        sorted(
            records,
            key=lambda one: merge_recheck.priority(one, bases.for_task(one).base),
        )
    )
