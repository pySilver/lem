"""Close one question page in one agterm session, while that session's overlay still shows it.

`lem ask` closes its own page through here, as `shows` tells it: the page that the session's
own temporary folder holds. `agtermctl session overlay close` names a session and no page, so
the tree is read first: the second of two closes finds no page and closes nothing.
"""

from typing import TYPE_CHECKING

from lem.app.asking import overlay_read, overlay_tree
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

TARGET = "--target"


def close(
    environ: Mapping[str, str],
    session: str,
    page: str,
    *,
    shows: Callable[[tuple[overlay_tree.Overlay, ...], str], bool],
) -> bool:
    """Close the session's overlay while it shows this page; False when it shows another
    page or none."""
    if not shows(overlay_tree.read(environ, session), page):
        return False
    told = overlay_read.reply(environ, "close", TARGET, session)
    if not told.ok or told.error:
        raise Unanswered("agtermctl", told.error or "the question page did not close")
    return True
