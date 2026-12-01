"""The page's head, the phone's bar and the bar above the view (`board_pages.layout` and `topbar`
on `main`): the title with what builds and what waits, the stream, and the way to a new task where
the page may act. The bar above the view names the view and the base branch its tasks land on, and
holds no status: each column of Tasks says its own (`column_line`), each other view counts in its
own headings, and the status bar says whether the board is live."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.layout import Head, Phonebar, Topbar
from lem.board.inputs.names import title_of
from lem.board.views.frame import counted

if TYPE_CHECKING:
    from lem.board.views.world import World

DEMO = "DEMO · "
# The title of each view.
TITLES = MappingProxyType(
    {
        "tasks": "Tasks",
        "waits": "Waits for you",
        "backlog": "Backlog",
        "activity": "Activity",
        "done": "Older ended tasks",
    }
)


def head(world: World, title: str, counts: counted.Counted, *, joined: bool) -> Head:
    """The page's head: its title, its stream and version, and the agterm jump on this Mac."""
    viewer = world.viewer
    mark = DEMO if world.demo else ""
    repo = f"{viewer.host}/{viewer.workspace}" if joined else world.place.repo
    if viewer.task is None:
        builds = counts.count("build", "building")
        named = (
            f"{mark}{title} · Lem · {repo} · {builds} build · {counts.waits} for you"
        )
    else:
        named = task_title(counts, viewer.task, mark, repo)
    return Head(
        title=named,
        stream=f"{viewer.base}/stream",
        version=world.version,
        jump=f"{viewer.base}/agterm" if viewer.local else None,
    )


def task_title(counts: counted.Counted, slug: str, mark: str, repo: str) -> str:
    """The title of a page whose panel shows the task `slug`."""
    label = label_of(counts, slug)
    title = title_of(slug)
    return f"{mark}{title} · {label} · Lem · {repo}"


def label_of(counts: counted.Counted, slug: str) -> str:
    """The words of the state of the task `slug`, or that it has none yet."""
    labels = (
        where.label for seen, where in counts.placed if seen.record.task.slug == slug
    )
    return next(labels, "no state yet")


def phonebar(world: World, counts: counted.Counted) -> Phonebar:
    """The bar at the top of a phone."""
    workspace = world.viewer.workspace
    title = f"{workspace} · demo data" if world.demo else workspace
    said = counted.tasks_said(counts.waits)
    return Phonebar(
        title=title,
        waits=counts.waits,
        waits_label=f"{said}: open the list",
        new_task=new_task(world),
    )


def topbar(world: World, title: str) -> Topbar:
    """The bar above the view: its name, the base its tasks land on, and the way to a new
    task."""
    return Topbar(title=title, base=world.place.base, new_task=new_task(world))


def new_task(world: World) -> str | None:
    """The way to a new task, where the page may act."""
    viewer = world.viewer
    return f"{viewer.base}/new" if viewer.may_act else None
