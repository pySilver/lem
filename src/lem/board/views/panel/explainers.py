"""The list Explainers on a task's Overview (criteria 7 and 10 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): every explainer page of the task's
`explainer/` folder, newest first, each with its title and what it is for, and the address of its
view over the whole board (`board/explainer_page.py`).

A page is an approval's `KIND-N.html` (`model/task/explainers.py`) or a merge's
`TIP/explainer.html`, the form of Lem 0.4.26 too; any other file of the folder is no explainer,
and the tab Artifacts still lists it. A page's title is its `<title>` (`explainer_titles.py`),
else its name.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs import clock
from lem.board.inputs.explainer import Explainer
from lem.board.views.artifacts import addresses, listing
from lem.model.landing.explainer import FOLDER, PAGE
from lem.model.task import explainers

if TYPE_CHECKING:
    from lem.board.views.facts import Stat
    from lem.board.views.world import Seen, World
    from lem.records.base import Moment

PREFIX = f"{FOLDER}/"
MERGE = "merge"
# What each kind of page is for, as the owner reads it.
WORDS = MappingProxyType(
    {
        "interview": "interview",
        "criteria": "criteria",
        "question": "question",
        "breaker": "safety stop",
        "plan": "plan",
    }
)


def kind_of(name: str) -> str | None:
    """What the page `name`, its path inside `explainer/`, is for; None for a file that is no
    explainer page."""
    if not listing.listed(name):
        return None
    found = explainers.parsed(name)
    if found is not None:
        return WORDS[found[0]]
    tip, slash, page = name.partition("/")
    return MERGE if slash and tip and page == PAGE else None


def name_of(path: str) -> str | None:
    """The name inside `explainer/` of the explainer page at `path` in the task's folder, or
    None."""
    if not path.startswith(PREFIX):
        return None
    name = path.removeprefix(PREFIX)
    return name if kind_of(name) else None


def explainers_of(world: World, seen: Seen) -> tuple[Explainer, ...]:
    """The explainer pages of the task `seen`, newest first."""
    titles = dict(seen.titles)
    slug = seen.record.task.slug
    rows = (row(world, slug, stat, titles) for stat in seen.stats)
    found = [one for one in rows if one is not None]
    found.sort(key=order, reverse=True)
    return tuple(found)


def order(one: Explainer) -> tuple[Moment, str]:
    """The key of a row's place, oldest first, which `explainers_of` reverses: when its file
    changed, then its address."""
    return one.at.at, one.href


def row(
    world: World, slug: str, stat: Stat, titles: dict[str, str]
) -> Explainer | None:
    """The row of the file `stat` of the task `slug`, or None when it is no explainer page."""
    top, _, name = stat.path.partition("/")
    kind = kind_of(name) if top == FOLDER else None
    if kind is None:
        return None
    now, zone = world.clock.now, world.clock.zone
    return Explainer(
        title=titles.get(stat.path) or name,
        kind=kind,
        href=addresses.explainer_href(world, slug, name),
        at=clock.fixed(stat.changed, now, zone, "When the page was written"),
    )
