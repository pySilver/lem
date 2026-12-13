"""The rows of a task's explainer pages (criteria 7 and 10 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): every explainer page of the task's
`explainer/` folder, newest first, each with its title and what it is for, and the address of its
view over the whole board (`board/explainer_page.py`).

A page is an approval's `KIND-N.html` (`model/task/explainers.py`) or a merge's
`TIP/explainer.html`, the form of Lem 0.4.26 too; any other file of the folder is no explainer,
and the tab Artifacts still lists it. A page's title is its `<title>` (`explainer_titles.py`),
else its name.

The Artifacts page takes the rows of `explainers_of`, each at the time its file changed. The
Overview takes those of `placed_of` (`docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`,
criterion 5): each at the time it was made, which a merge page's record says (`explainer.json`
beside it, `records/landing/explainer.py:Page.at`), else at its file's time, since a later write
(the quiz of `model/landing/read_questions.py`) moves the file's time and not the page's; and a
merge page with its commit and its round. `current_explainer.py` picks the one it shows.
"""

from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.inputs import clock
from lem.board.inputs.explainer import Explainer
from lem.board.views.artifacts import addresses, listing
from lem.model.landing.explainer import FOLDER, PAGE, RECORD
from lem.model.task import explainers

if TYPE_CHECKING:
    from lem.board.views.facts import Stat
    from lem.board.views.world import Seen, World
    from lem.records.base import Moment
    from lem.records.landing.explainer import Page

PREFIX = f"{FOLDER}/"
MERGE = "merge"
# The characters of a tip a row shows as its commit, as `git log --oneline` gives it here.
SHORT = 9
WRITTEN = "When the page was written"
MADE = "When the page was made"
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


@dataclass(frozen=True, slots=True)
class Placed:
    """A row of the Overview with what picks its place: the page's name inside `explainer/`,
    the row, and the landing's round its record names (None for a page of an approval, and for
    a merge page with no record or one of Lem 0.4.26)."""

    name: str
    row: Explainer
    round: int | None = None

    def place(self) -> tuple[Moment, str]:
        """The key of the row's place, as `order` gives it."""
        return order(self.row)


def record_of(path: str) -> str | None:
    """The path in the task's folder of the record beside the merge page at `path`
    (`explainer/TIP/explainer.json`), or None for a path that is no merge page."""
    name = name_of(path)
    if name is None or kind_of(name) != MERGE:
        return None
    tip = name.partition("/")[0]
    return f"{PREFIX}{tip}/{RECORD}"


def explainers_of(world: World, seen: Seen) -> tuple[Explainer, ...]:
    """The explainer pages of the task `seen`, newest first."""
    titles = dict(seen.titles)
    slug = seen.record.task.slug
    rows = (row(world, slug, stat, titles) for stat in seen.stats)
    found = [one for one in rows if one is not None]
    found.sort(key=order, reverse=True)
    return tuple(found)


def order(one: Explainer) -> tuple[Moment, str]:
    """The key of a row's place, oldest first, which `explainers_of` and `placed_of` reverse:
    the row's time (when its file changed; on the Overview, when a merge page's record says it
    was made), then its address."""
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
        at=clock.fixed(stat.changed, now, zone, WRITTEN),
    )


def placed_of(world: World, seen: Seen) -> tuple[Placed, ...]:
    """The explainer pages of the task `seen` as the Overview lists them, newest first by the
    time each was made."""
    titles = dict(seen.titles)
    records = dict(seen.made)
    rows = (placed(world, seen, stat, titles, records) for stat in seen.stats)
    found = [one for one in rows if one is not None]
    found.sort(key=Placed.place, reverse=True)
    return tuple(found)


def placed(
    world: World,
    seen: Seen,
    stat: Stat,
    titles: dict[str, str],
    records: dict[str, Page],
) -> Placed | None:
    """The row of the file `stat` on the Overview, with the records `records` of the merge
    pages by their paths; None when it is no explainer page."""
    listed = row(world, seen.record.task.slug, stat, titles)
    if listed is None:
        return None
    name = stat.path.removeprefix(PREFIX)
    if listed.kind != MERGE:
        return Placed(name=name, row=listed)
    page = records.get(record_of(stat.path) or "")
    return merge_row(world, name, listed, page)


def merge_row(world: World, name: str, listed: Explainer, page: Page | None) -> Placed:
    """The row `listed` of the merge page `name` on the Overview: at the time its record
    `page` says it was made, with its commit and its round; at its file's time with no
    record."""
    commit = name.partition("/")[0][:SHORT]
    if page is None:
        return Placed(name=name, row=replace(listed, commit=commit))
    at = clock.fixed(page.at, world.clock.now, world.clock.zone, MADE)
    turn = None if page.round is None else f"round {page.round}"
    shown = replace(listed, at=at, commit=commit, round=turn)
    return Placed(name=name, row=shown, round=page.round)
