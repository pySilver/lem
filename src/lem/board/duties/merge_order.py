"""Read each task's base before the server picks its next merge, and ask the order rule
(`order.decide`) for the order of the tries: the front of the merge line alone while a task holds
it, else a passed run on the current base first."""

from typing import TYPE_CHECKING

from lem.model.landing import merge_recheck, order

if TYPE_CHECKING:
    from lem.app.owner.merge_bases import Bases
    from lem.records.base import Slug
    from lem.records.record import Record


def ordered(
    bases: Bases, records: tuple[Record, ...], holder: Slug | None = None
) -> tuple[Record, ...]:
    """The task at the front of the merge line alone, while one holds it (`holder`); else
    every task, the existing order kept within each group of passed or stale checks: the
    records whose step of the order rule is `try`, in the order of the steps."""
    given: list[order.Tried] = []
    left: dict[Slug, list[Record]] = {}
    for one in records:
        given.append(
            order.Tried(
                slug=one.task.slug,
                current=not merge_recheck.priority(one, bases.for_task(one).base),
            ),
        )
        left.setdefault(one.task.slug, []).append(one)
    facts = order.Facts(tried=tuple(given), front=holder)
    tries = order.decide(facts).of("try")
    return tuple(left[slug].pop(0) for slug in tries)
