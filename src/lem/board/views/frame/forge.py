"""The pull requests open now (`board_pages.topbar` on `main`): whether each pull request
proposed is green, which the line under Checks and review counts."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.board.views.world import Seen


def proposed(tasks: Iterable[Seen]) -> list[bool]:
    """Whether each pull request proposed now, of the open tasks among `tasks`, is green."""
    open_tasks = (seen.record for seen in tasks if seen.record.task.status == "open")
    landings = (record.landing for record in open_tasks if record.landing)
    return [landing.proposed.green for landing in landings if landing.proposed]
