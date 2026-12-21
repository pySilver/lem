"""A task's card on its column of Tasks (`board_pages.task_card` on `main`): its title, what was
asked, its line and that line's hover, its time, the bar of its plan, and its chips, the newest
commit of its branch last (`newest.py`). A card links each place once: the chip of its pull
request is the link, and the line names the number in words."""

import re
from typing import TYPE_CHECKING

from lem.board.inputs import clock, names
from lem.board.inputs.tasks import Progress, TaskCard
from lem.board.views import chips, hovers, newest, owed, telling, words
from lem.board.views.panel.waiting import queued_words
from lem.model.landing import review_owed
from lem.model.owner import turns

if TYPE_CHECKING:
    from lem.board.inputs.parts import When
    from lem.board.views.standing import Standing
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows

DONE = "done"
JOB = re.compile(r"task (?P<at>\d+) of \d+")


def card(world: World, seen: Seen, where: Standing, title: str, rows: Rows) -> TaskCard:
    """A task's card on the column titled `title`; `rows` are the workspace's rows of what
    waits."""
    task = seen.record.task
    named = names.title_of(task.slug)
    mine = owed.mine(rows, task.slug)
    return TaskCard(
        slug=task.slug,
        title=named,
        href=names.task_href(world.viewer.base, task.slug),
        ask=ask_of(task.ask, named),
        status=task.status,
        look=where.look,
        line=line_of(seen, where, title, queued_words(world, seen, mine)),
        line_title=hovers.hover(task, not_green(seen)),
        live=where.live and where.column != DONE,
        since=time_of(world, seen, where),
        progress=progress_of(seen, where),
        chips=(
            *chips.chips(seen, mine, world.clock),
            *filter(None, (newest.commit_chip(seen, where.column, world.clock.now),)),
        ),
        selected=task.slug == world.viewer.task,
    )


def line_of(seen: Seen, where: Standing, title: str, queued: str | None) -> str:
    """The card's line, with the pull request that its chip links in words only; a queued
    task behind others says what its header's "Waits for" says, or its large card's head once
    its turn is given (`queued`)."""
    said = queued or telling.line(seen.record, where, title)
    landing = seen.record.landing
    if landing is None or landing.pull is None:
        return said
    return words.unlinked(said, landing.pull.url)


def ask_of(ask: str, title: str) -> str | None:
    """What was asked, none when it says what the title says."""
    flat = " ".join(ask.split())
    return None if not flat or flat.lower() == title.lower() else flat


def time_of(world: World, seen: Seen, where: Standing) -> When:
    """How long the task is in its place (in the shape, for its wait there), or how long ago
    it ended."""
    now, zone = world.clock.now, world.clock.zone
    stamp = clock.stamp(where.since, now, zone)
    if where.column == DONE:
        return clock.gone(where.since, now, f"ended {stamp}")
    place = "the shape" if turns.shaped(seen.record.task) else "this state"
    return clock.since(where.since, now, f"in {place} since {stamp}")


def progress_of(seen: Seen, where: Standing) -> Progress | None:
    """The bar of a task that builds its plan: the task of the plan that runs."""
    task = seen.record.task
    total = task.plan.tasks if task.plan else None
    at = running_task(seen)
    if where.column != "build" or at is None or not total:
        return None
    return Progress(
        at=at,
        of=total,
        title=f"task {at} of {total} of the plan",
        done=round(100 * (at - 1) / total, 3),
        width=round(100 / total, 3),
    )


def running_task(seen: Seen) -> int | None:
    """The number of the plan's task that runs (`task 2 of 3`), or None."""
    jobs = [
        span.job or ""
        for span in seen.record.task.spans
        if span.name == "task" and span.end is None
    ]
    found = JOB.match(jobs[-1]) if jobs else None
    return int(found["at"]) if found else None


def not_green(seen: Seen) -> str | None:
    """`not green` for a task whose proposal is not green, the hover of its line; with the
    reason while its own commits owe the short read of changed output."""
    record = seen.record
    if review_owed.seen(record):
        return f"not green: {review_owed.REASON}"
    proposed = record.landing.proposed if record.landing else None
    return "not green" if proposed and not proposed.green else None
