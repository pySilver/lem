"""What the views read beside the records of the owner and the forge: the board server's last
look at the forge (`board_model.forge_look` on `main`: when it looked, the tasks whose pull
request it called conflicting at the head Lem proposed last, and the last look that failed; a
file that does not read is the problem the status bar says)."""

from typing import TYPE_CHECKING

from lem.app.owner import forge, forge_open
from lem.board.views.world import Forge

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


def forge_of(state: Path, records: tuple[Record, ...]) -> Forge:
    """The look of the state folder `state` at the forge, over the workspace's records."""
    look = forge.read(state)
    conflicts = frozenset(
        record.task.slug for record in records if forge.conflicts(look, record)
    )
    return Forge(
        looked=look.looked,
        conflicts=conflicts,
        problem=look.said,
        looks=forge_open.looks_of(look),
        failed=look.failed,
        failure=look.failure,
    )
