"""The tab a task's panel shows besides its Overview (`board_task.panel` on `main`): the other
views' tabs, from the functions the caller passes."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from functools import partial

    from lem.board.inputs.task.panel import Panel, Shows
    from lem.board.views.panel.opened import Sections, Shown

TABS = ("criteria", "checks", "timeline", "artifacts")


def body(base: partial[Panel], shows: Shows, shown: Shown, sections: Sections) -> Panel:
    """Construct the panel with its one required body."""
    if shows not in TABS:
        raise ValueError(f"the panel has no tab {shows}")
    drawn = getattr(sections, shows)
    if drawn is None:
        raise ValueError(f"the panel needs its {shows} section")
    return base(**{shows: drawn(shown.world, shown.seen)})
