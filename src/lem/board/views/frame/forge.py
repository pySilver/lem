"""The pull requests open now (`board_pages.topbar` on `main`): whether each pull request
proposed is green, which the line under Checks and review counts. One whose own commits owe the
short read of changed output counts as not green (`review_owed.shows_green`)."""

from typing import TYPE_CHECKING

from lem.model.landing import review_owed

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.board.views.world import Seen


def proposed(tasks: Iterable[Seen]) -> list[bool]:
    """Whether each pull request proposed now, of the open tasks among `tasks`, is green."""
    open_tasks = (seen.record for seen in tasks if seen.record.task.status == "open")
    proposed_ones = (one for one in open_tasks if one.landing and one.landing.proposed)
    return [review_owed.shows_green(one) for one in proposed_ones]
