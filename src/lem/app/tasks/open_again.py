"""The same `lem task open` again: a retry of the same words under the same slug passes, and
other words, another ticket or another feature under that slug are another request, refused. A
part found again before its feature waits for it goes on to the open's fetch and its join
(`feature.py`).

The way a task runs is chosen once, at its open, and read from its record: a retry whose way
(without the owner for `--auto` or `--night`, `opening.autonomous_of`) is not the one its open
wrote is refused, so a night's retry of its own open passes and a retry with no key of a task
`--auto` opened does not (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`,
task 1, decision 22).
"""

from typing import TYPE_CHECKING

from lem.app.tasks import feature
from lem.app.tasks.opening import autonomous_of, ticket_of, words_of
from lem.kernel import errors
from lem.model.task import claim, part_of

if TYPE_CHECKING:
    from lem.app.tasks.opening import Asked
    from lem.records.record import Record
    from lem.records.task import Task
    from lem.records.tickets import Ticket, Tracker


def again(
    every: tuple[Record, ...], asked: Asked, ticket: Ticket | None
) -> Record | None:
    """The task of the same slug when its words and its ticket are the same (a retry), or
    None when there is none; refused when it holds other words, another ticket, or ended."""
    same = (one for one in every if one.task.slug == asked.slug)
    found = next(same, None)
    if found is None:
        return None
    task = found.task
    if task.status in claim.ENDED:
        raise errors.Refusal(
            "task-ended",
            f"the task {task.slug} is {task.status}, and a new task takes a slug of its own",
            "add a word to the slug",
        )
    if task.ask.split() != words_of(asked).split():
        raise errors.Refusal(
            "task-exists",
            f"the task {task.slug} holds other words already ({task.ask!r}), and a "
            "task's words are written once",
            "this is another request under the same name: add a word to the slug",
        )
    if ticket is not None and not claim.same(task.ticket, ticket):
        raise errors.Refusal(
            "task-exists",
            f"the task {task.slug} holds another ticket than {ticket.id}",
            f"give the task for {ticket.id} another slug",
        )
    way_kept(task, asked)
    return found


def opened_without_him(task: Task) -> bool:
    """Whether the task's open wrote the way without the owner: the key `--auto` or a night,
    on this release or on Lem 0.4.26, whose night's open wrote no `autonomous`."""
    return task.autonomous or task.night is not None


def way_kept(task: Task, asked: Asked) -> None:
    """Refused when the retry asks another way than the one the task's open wrote."""
    if autonomous_of(asked) == opened_without_him(task):
        return
    way = "without the owner" if opened_without_him(task) else "with the owner"
    raise errors.Refusal(
        "task-way",
        f"the task {task.slug} runs {way}, as its open chose, and a task's way is chosen "
        "once, at its open",
        f"to run it the other way, drop it with /lem drop {task.slug} and open a new task "
        "under another slug, with --auto for a task that runs without the owner or without "
        "it for one that runs with the owner",
    )


def existing(
    every: tuple[Record, ...], asked: Asked, kind: Tracker | None
) -> Task | None:
    """The task an item already has on the board, or the same open asked for again; refused
    when the same slug names another feature."""
    retry = earlier(every, asked, kind)
    if retry is None:
        return None
    refused = part_of.same_part(retry, asked.part_of)
    if retry.slug == asked.slug and refused is not None:
        raise refused
    return retry


def done(
    every: tuple[Record, ...],
    asked: Asked,
    kind: Tracker | None,
) -> Task | None:
    """The task found again when nothing is left to write for it (`feature.waiting`)."""
    retry = existing(every, asked, kind)
    if retry is None or not feature.waiting(every, retry):
        return None
    return retry


def earlier(
    every: tuple[Record, ...], asked: Asked, kind: Tracker | None
) -> Task | None:
    """The task an item already has on the board, or the same open asked for again."""
    if asked.owner_act is not None and asked.backlog_item is not None:
        holding = claim.item_holder(asked.backlog_item, every)
        if holding is not None:
            return holding
    retry = again(every, asked, ticket_of(asked, kind))
    return None if retry is None else retry.task
