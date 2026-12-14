"""The sidebar of every page of a workspace (`board_pages.sidebar`, `notices` and `rail` on
`main`): the repository and the beacon, the notices, what waits for the owner (the lines of an
open first, oldest first, then one row for each task), the views with their counts, the flags of
the folded rail, and the switcher of the workspaces at its foot."""

from typing import TYPE_CHECKING

from lem.board.inputs.names import plural
from lem.board.inputs.sidebar import Flag, Sidebar
from lem.board.views.frame import counted, notices, views, waiting

if TYPE_CHECKING:
    from lem.board.inputs.sidebar import Notice
    from lem.board.inputs.switcher import Switcher
    from lem.board.views.world import World

BEACON = "lem serve reads this workspace's files and tells the page each change"


def sidebar(
    world: World,
    counts: counted.Counted,
    backlog: int | None,
    switcher: Switcher,
    problems: tuple[str, ...] = (),
) -> Sidebar:
    """The sidebar; `backlog` counts items that are still work (None with no read)."""
    repo, base = world.place.repo, world.place.base
    found = notices.notices(world, counts)
    return Sidebar(
        repo=repo,
        repo_title=f"{repo} · tasks land on {base}",
        beacon="; ".join(problems) or BEACON,
        beacon_bad=bool(problems),
        notices=found,
        waits_count=counts.waits,
        waits_title=waits_title(counts),
        lines=waiting.lines(world),
        waits=waiting.waiting(world, counts.stacks),
        views=views.buttons(world, counts, backlog),
        flags=flags(found),
        switcher=switcher,
    )


def waits_title(counts: counted.Counted) -> str:
    """The hover of the head of what waits: `3 things you do, in 2 tasks`, after `1 line of
    an open waits for your answer · ` when one waits, and that line alone when no task
    waits."""
    tasks = len(counts.stacks)
    done = f"{plural(counts.things, 'thing')} you do, in {plural(tasks, 'task')}"
    asked = len(counts.lines)
    if not asked:
        return done
    verb = "waits" if asked == 1 else "wait"
    lines = f"{plural(asked, 'line')} of an open {verb} for your answer"
    return f"{lines} · {done}" if tasks else lines


def flags(found: tuple[Notice, ...]) -> tuple[Flag, ...]:
    """The marks of the folded rail: demo data, a newer release of Lem, the tasks stopped."""
    marks = [flag_of(notice) for notice in found if notice.kind == "demo"]
    marks.extend(ready_flag(notice) for notice in found if notice.kind == "update")
    bad = sum(1 for notice in found if notice.kind == "blocked")
    if bad:
        title = f"{plural(bad, 'task')} stopped: unfold the sidebar"
        marks.append(Flag(kind="bad", look="bad", title=title, count=bad))
    return tuple(marks)


def flag_of(notice: Notice) -> Flag:
    """The rail's mark of demo data."""
    said = notice.said
    lowered = said[:1].lower() + said[1:]
    return Flag(kind="demo", title=f"Demo data: {lowered}")


def ready_flag(notice: Notice) -> Flag:
    """The rail's mark of a newer release of Lem: `Lem 0.4.33 is ready: unfold the
    sidebar`."""
    return Flag(
        kind="update",
        look=notice.look,
        icon=notice.icon or "bell",
        title=f"{notice.head}: unfold the sidebar",
    )


def says(counts: counted.Counted) -> str:
    """What the workspace's tasks do, as the switcher says it: `5 wait for you · 2 build ·
    1 queued · 1 in checks and review`."""
    waits = counts.waits
    head = counted.waits_said(waits) if waits else "nothing waits for you"
    return f"{head} · {runs(counts)}"


def runs(counts: counted.Counted) -> str:
    """What builds, what is queued and what is checked, each part only when it is not zero:
    `2 build · 1 queued · 1 in checks and review`."""
    building = counts.count("build", "building")
    queued = counts.queued
    checks = counts.count("checks")
    verb = "builds" if building == 1 else "build"
    parts = (
        f"{building} {verb}" if building else "",
        f"{queued} queued" if queued else "",
        f"{checks} in checks and review" if checks else "",
    )
    return " · ".join(part for part in parts if part) or "nothing runs"
