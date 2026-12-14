"""The notices at the top of the sidebar: demo data, a newer release of Lem with its Update
button, and each blocked task with its line. The release's notice is of this Mac's own board: the
server's look holds it (`board/release_look.py`), and a page that the board renders for a joined
board has none (`pages/workspace.py`). The review's stop, and a hold that waits for a release of
Lem or for the owner's step (`model/landing/waits_for.py`), appear among the questions that wait
for the owner (`waits/kinds.py`)."""

from typing import TYPE_CHECKING

from lem.board.inputs.names import plural, task_href, title_of
from lem.board.inputs.sidebar import Notice
from lem.board.views import telling, words
from lem.kernel.release import numbers
from lem.model.landing import review_stop, waits_for
from lem.records.holds import Blocked

if TYPE_CHECKING:
    from lem.board.views.frame.counted import Counted
    from lem.board.views.world import Ready, Seen, World

ALERT = "triangle-exclamation"
READY = "bell"
DEMO = "These tasks are examples and not real work. Nothing on this page waits for you."
DEMO_NOTICE = Notice(
    id="notice-demo", kind="demo", icon=ALERT, head="Demo data.", said=DEMO
)


def notices(world: World, counts: Counted) -> tuple[Notice, ...]:
    """Every notice of the page, in its order."""
    demo = DEMO_NOTICE if world.demo else None
    ready = None if world.release is None else update(world.release)
    held = filter(stopped, (pair[0] for pair in counts.placed))
    first = tuple(notice for notice in (demo, ready) if notice is not None)
    return first + tuple(blocked(world, seen) for seen in held)


def update(ready: Ready) -> Notice:
    """The notice of a newer release, `Lem 0.4.33 is ready`, with the Update button: what is
    behind, the app or the installs of its plugin."""
    newest = ready.news.newest.number
    return Notice(
        id="notice-update",
        kind="update",
        look="lem",
        icon=READY,
        head=f"Lem {newest} is ready",
        said=behind_said(ready),
    )


def behind_said(ready: Ready) -> str:
    """What is behind the newest release: `This Mac runs Lem 0.4.32.`, or the install of its
    plugin that is (`lem@lem for the user is at 0.4.32.`), or how many are."""
    app = ready.installs.app
    if numbers(app) < numbers(ready.news.newest.number):
        return f"This Mac runs Lem {app}."
    behind = ready.news.behind
    if len(behind) != 1:
        return f"{plural(len(behind), 'install')} of its plugin are behind."
    one = behind[0]
    if one.version is None:
        return f"{one.name} is behind."
    return f"{one.name} is at {one.version}."


def stopped(seen: Seen) -> bool:
    """Whether a task that did not end is blocked; a task the review's stop holds waits for
    the owner's answer, and one that a hold of a release or of his step holds for his turn,
    and neither is blocked."""
    task = seen.record.task
    ended = task.status in {"landed", "answered", "dropped"}
    held = isinstance(task.hold, Blocked)
    turn = review_stop.waiting(task) or waits_for.held(task)
    return not ended and held and turn is None


def blocked(world: World, seen: Seen) -> Notice:
    """The notice of a blocked task, with its line."""
    task = seen.record.task
    line = telling.said(seen.record)
    said = words.capital(line) if line else "No line is on record."
    return Notice(
        id=f"notice-blocked-{task.slug}",
        kind="blocked",
        look="bad",
        icon=ALERT,
        head="Blocked:",
        said=said,
        task=task_href(world.viewer.base, task.slug),
        task_title=title_of(task.slug),
    )
