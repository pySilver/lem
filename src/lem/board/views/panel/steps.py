"""The tab or step a task's panel shows besides its Overview (`board_task.panel` on `main`): the
other views' tabs from the functions the caller passes, and the card of the task's session, or
the step that says it no longer waits."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.steps import NotNow
from lem.board.views.panel.card import card

if TYPE_CHECKING:
    from functools import partial

    from lem.board.inputs.task.panel import Panel, Shows
    from lem.board.views.panel.opened import Opened, Sections, Shown

TABS = ("criteria", "checks", "timeline", "artifacts")


def body(
    base: partial[Panel], shows: Shows, shown: Shown, opened: Opened, sections: Sections
) -> Panel:
    """Construct the panel with its one required body."""
    if shows in TABS:
        drawn = getattr(sections, shows)
        if drawn is None:
            raise ValueError(f"the panel needs its {shows} section")
        return base(**{shows: drawn(shown.world, shown.seen)})
    made = card(shown.world, shown.seen, shown.rows, opened.page or "")
    key = "not_now" if isinstance(made, NotNow) else shows
    return base(**{key: made})
