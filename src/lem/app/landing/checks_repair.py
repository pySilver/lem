"""Record the stage's repair block under the task's step lock. The block's one place is the board's
server's message in the owner's Inbox, so the command's `say` is the one line the session shows:
the block in plain words, the board's address of the task's thread (`link`, which the command
line reads), and that he may type his answer in the session."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.model.landing import repair_limit
from lem.model.owner import inbox_line
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

# The step's name on the task's step lock, which names its command.
STEP = "land checks --repair-limit"


def run(folder: Path, slug: str, link: str | None = None) -> Envelope:
    """Block the landing after the stage's two unsuccessful repairs, with the board's address
    `link` of the task's thread in the line."""
    state = places.workspace(folder).state
    tasks.read(state, slug)
    now = clock.now()
    with steps.step(state, slug, STEP, now):
        record = release.checked(state, slug)
        updated = repair_limit.blocked(record, now)
        if updated is not record:
            updated = tasks.update(state, slug, lambda _: updated, record.revision)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(updated.task)),
        say=inbox_line.line(
            f"The landing of {slug} waits for the owner: {repair_limit.WHY}", slug, link
        ),
    )
