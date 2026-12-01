"""The line under each column's name on the view Tasks: what its tasks do now, each part a count
and its words, and a part that counts no task left out. Building says how many tasks are at work
and how many are queued; Checks and review, how many of its pull requests are open and green and
how many are not, the second in the owner's amber, so that a pull request of the column that is
not green says so on the line; Done, how many tasks landed today on the page's clock. Waits for
you has no line: its cards say what each one needs, a pull request whose merge waits for the
owner among them, with its own chip "not green", and this line does not count it."""

from typing import TYPE_CHECKING, NamedTuple

from lem.board.inputs.names import plural
from lem.board.inputs.tasks import Said
from lem.board.views.frame import forge

if TYPE_CHECKING:
    from collections.abc import Sequence

    from lem.board.inputs.text import Look
    from lem.board.views.world import Seen, World

QUEUED = "queued"
AMBER: Look = "you"


class Part(NamedTuple):
    """A part of the line before it is said: how many tasks it counts, its words, and its
    look."""

    count: int
    words: str
    look: Look | None = None


def line(world: World, key: str, tasks: Sequence[Seen]) -> tuple[Said, ...]:
    """The line under the column `key`, from the tasks that stand in it."""
    if key == "build":
        return building(tasks)
    if key == "checks":
        return checking(tasks)
    if key == "done":
        return landed(world, tasks)
    return ()


def building(tasks: Sequence[Seen]) -> tuple[Said, ...]:
    """`1 at work · 3 queued`: every task of Building that is not queued is at work, since a
    task that waits for the owner stands in his column."""
    queued = sum(1 for seen in tasks if seen.record.task.status == QUEUED)
    at_work = len(tasks) - queued
    return parts(
        Part(at_work, f"{at_work} at work"), Part(queued, f"{queued} {QUEUED}")
    )


def checking(tasks: Sequence[Seen]) -> tuple[Said, ...]:
    """`1 pull request open, green · 1 not green`, the second in amber; with no green one,
    `2 pull requests open, not green`, in amber."""
    greens = forge.proposed(tasks)
    good = greens.count(True)
    bad = len(greens) - good
    return parts(
        Part(good, f"{plural(good, 'pull request')} open, green"),
        Part(bad, not_green(good, bad), AMBER),
    )


def not_green(good: int, bad: int) -> str:
    """`1 not green` after the green ones, or `2 pull requests open, not green` alone."""
    if good:
        return f"{bad} not green"
    return f"{plural(bad, 'pull request')} open, not green"


def landed(world: World, tasks: Sequence[Seen]) -> tuple[Said, ...]:
    """`14 landed today`, on the clock of the page."""
    zone = world.clock.zone
    today = world.clock.now.astimezone(zone).date()
    count = sum(
        1
        for seen in tasks
        if seen.record.task.status == "landed"
        and seen.record.task.since.astimezone(zone).date() == today
    )
    return parts(Part(count, f"{count} landed today"))


def parts(*found: Part) -> tuple[Said, ...]:
    """The parts that count a task, each with its words and look."""
    counting = [part for part in found if part.count]
    return tuple(Said(words=part.words, look=part.look) for part in counting)
