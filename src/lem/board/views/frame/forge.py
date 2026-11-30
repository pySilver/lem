"""The pull requests open now and the board's look at GitHub (`board_pages.topbar` on `main`):
whether each pull request proposed is green, which the line under Checks and review counts, and
how long the board's own look at GitHub counts as fresh."""

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.board.views.world import Seen

# How long the board's own look at GitHub counts as fresh: a few of its looks, a guess
# (`BOARD_LOOK_FRESH` on `main`).
FRESH = timedelta(minutes=10)


def proposed(tasks: Iterable[Seen]) -> list[bool]:
    """Whether each pull request proposed now, of the open tasks among `tasks`, is green."""
    open_tasks = (seen.record for seen in tasks if seen.record.task.status == "open")
    landings = (record.landing for record in open_tasks if record.landing)
    return [landing.proposed.green for landing in landings if landing.proposed]
