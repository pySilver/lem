"""Whether a group of the backlog is open as the page draws it: as the owner left it on his
device, which the board's cookie keeps (`board/prefs.py`), else as it opens first. The reviewer's
items and Worth doing open first; Later, No verdict and Decided against open folded, since the
backlog held 170 items in five groups on 2026-12-06 and Decided against grows with each retro
(criterion 12 of `docs/plans/2026-12-06-board-quirks-copy-mark-and-spacing.md`)."""

from typing import TYPE_CHECKING

from lem.board.views.backlog.groups import REVIEWER

if TYPE_CHECKING:
    from lem.board.inputs.layout import Viewer

OPEN_FIRST = frozenset((REVIEWER, "yes"))


def opened(key: str, viewer: Viewer) -> bool:
    """Whether the group `key` is open as the page draws it for `viewer`: as the owner left
    it on this device, else as it opens first."""
    if key in viewer.shelves_open:
        return True
    if key in viewer.shelves_shut:
        return False
    return key in OPEN_FIRST
