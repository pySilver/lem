"""The one list of what waits for the owner (`board_model.waits_of`, `wait_stacks` and
`wait_count` on `main`): one row for each thing he does, the most pressing first, and the same
rows grouped by task.

A stop the guard logged, or a session the task lacks, comes first; then a breaker, his wait in
his turn, a task queued after a dropped one, his block (or a landed task's cleanup that the board
server took and that refused), an answered task's choice that waits in his Inbox; a plan to read;
a merge review that calls him; and last a pull request whose merge waits for him. An ended task
has only its session's row, the row of its cleanup that refused, and the row of its choice. The
choice's own message in his Inbox is its one message (`addons/inbox/source.py`). Only a task
with no other row may have the row of a due step that its session did not start (`stalled.py`):
his own rows win. Rows of one kind keep the order of the moments they show (`looks.waited`). A
task counts once, however many of its things wait.
"""

from itertools import chain
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.asks import made
from lem.model.owner import held, merges, need, stalled
from lem.model.owner.looks import Row, waited
from lem.records.holds import Parked

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.model.owner.looks import Look, Looks, Rows
    from lem.records.base import Moment
    from lem.records.task import Task

ENDED = need.ENDED
# The order of the kinds: what stops a task first, a merge review before its merge.
ORDER = MappingProxyType(
    {
        "breaker": 0,
        "session": 0,
        "stopped": 0,
        "criteria": 1,
        "held": 1,
        "after_dropped": 1,
        "blocked": 1,
        "choice": 1,
        "plan": 2,
        "review": 3,
        "merge": 4,
    }
)


def rows(looks: Looks, *, now: Moment, tasks: Mapping[str, Task] | None = None) -> Rows:
    """Every row of what waits for the owner, in the list's order. `tasks` is every task by its
    slug when `looks` holds only some of them: a task's rows read the other tasks' records
    beside its look (`need.session_rows`, `held.after_rows`), so each task's rows are those
    that a look at every task gives it."""
    every = tasks or {look.record.task.slug: look.record.task for look in looks}
    each = (rows_of(look, every, now=now) for look in looks)
    return tuple(sorted(chain.from_iterable(each), key=order_of))


def order_of(row: Row) -> tuple[int, Moment]:
    """The place of a row: its kind's, then the moment it shows."""
    return ORDER[row.kind], waited(row)


def rows_of(look: Look, tasks: Mapping[str, Task], *, now: Moment) -> Rows:
    """The rows of one task."""
    task = look.record.task
    hold = task.hold
    first = need.session_rows(look, tasks, now)
    if task.status in ENDED:
        found = first + unclean_rows(look) + choice_rows(look)
    elif isinstance(hold, Parked):
        found = first
    else:
        found = first + going_rows(look, tasks)
    return found or stalled.rows(look, tasks, now)


def going_rows(look: Look, tasks: Mapping[str, Task]) -> Rows:
    """The rows of a task that did not end and is not parked, beside its session's."""
    asked = held.hold_rows(look) + held.after_rows(look, tasks)
    return asked + held.blocked_rows(look) + merges.merge_rows(look)


def unclean_rows(look: Look) -> Rows:
    """The row of a landed task whose cleanup the board server took and that refused, while
    the cleanup is still due: the owner's, or its session's, with the refusal's words."""
    record = look.record
    landing = record.landing
    unclean = landing.unclean if landing else None
    if unclean is None or landing is None or landing.phase == "ended":
        return ()
    slug = record.task.slug
    why = f"its cleanup waits: {unclean.why}"
    return (
        Row(
            kind="blocked", key=f"blocked:{slug}", task=slug, since=unclean.at, why=why
        ),
    )


def choice_rows(look: Look) -> Rows:
    """The row of an answered task whose session put a choice in the owner's Inbox, while a
    question of it is still open there: the Inbox took the ask (its receipt), and his answer or
    Lem's withdrawal is not on the record yet. It waits since the Inbox took the first such ask."""
    task = look.record.task
    if task.status != "answered":
        return ()
    taken = (
        ask.receipt.at
        for ask in task.asks
        if ask.place == "inbox" and ask.receipt is not None and made.waiting(ask)
    )
    since = min(taken, default=None)
    if since is None:
        return ()
    slug = task.slug
    return (Row(kind="choice", key=f"choice:{slug}", task=slug, since=since),)


def stacks(found: Rows) -> tuple[Rows, ...]:
    """The rows grouped by task, each group in the place of its first row and its rows in
    their order: a group of one row is that row, of two or more one stack that opens."""
    order: dict[str, list[Row]] = {}
    for row in found:
        order.setdefault(row.task, []).append(row)
    return tuple(tuple(group) for group in order.values())
