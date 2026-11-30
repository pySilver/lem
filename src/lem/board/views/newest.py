"""The chip of a card's newest commit (decision 8 of `docs/plans/2026-11-29-board-card-opens-at-
once.md`): the commit's first characters and how long ago it came, its subject in the chip's
hover, on a card whose branch has a commit of its own, in Building and in Checks and review. Each
new tip, a commit or a rebase, changes it, and the browser's clock moves its age."""

from typing import TYPE_CHECKING

from lem.board.inputs import clock
from lem.board.inputs.parts import Chip

if TYPE_CHECKING:
    from datetime import datetime

    from lem.board.views.standing import Column
    from lem.board.views.world import Seen

# The columns whose cards show their branch's newest commit: Building, and Checks and review.
COLUMNS: frozenset[Column] = frozenset(("build", "checks"))
# How many characters of the commit's id the chip shows, as `git log --oneline` does.
SHORT = 7


def commit_chip(seen: Seen, column: Column, now: datetime) -> Chip | None:
    """The chip of the newest commit of the task's branch, at the page's moment `now`; none
    in another column, or when the branch has no commit of its own."""
    head = seen.head
    if head is None or head.at is None or column not in COLUMNS:
        return None
    return Chip(
        label=head.sha[:SHORT],
        icon="code-commit",
        title=head.subject or None,
        when=clock.gone(head.at, now),
    )
