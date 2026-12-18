"""Retry a pull request edit left on record after a decision for the owner
(`app/landing/text_now.py`). His merge call waits for that text and a session may never return.

Try at once, then at each forge look. Write at the revision read so a concurrent edit leaves one
writer to retry. Show the problem until the edit holds. A running merge edits its own text.
Leave a release hold alone: the same Lem would exceed GitHub's limit again. A newer Lem lifts
the hold on read and the next look tries again.
"""

from typing import TYPE_CHECKING

from lem.app.landing import text_now
from lem.app.owner import forge_open
from lem.board.duties import forge_look
from lem.kernel.errors import Refusal
from lem.model.landing import waits_for
from lem.store import tasks

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.records.record import Record

NAME = "text"
# The pace of a retry, in minutes: one look at the forge.
MINUTES = forge_open.LOOK_SECONDS // 60


def waits(record: Record) -> bool:
    """Whether the task's pull request is on record with a newer text that waits, and no hold
    of a release keeps the task."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if waits_for.release_of(record.task) is not None:
        return False
    return proposed is not None and proposed.text_waits is not None


def due(duty: Duty, slug: str) -> bool:
    """Whether the task's edit may be tried now: it never failed, or a look at the forge
    passed since its last failure."""
    failed = duty.kept.failed.get((NAME, slug))
    return failed is None or duty.now - failed >= forge_look.SECONDS


def tried(duty: Duty, slug: str) -> None:
    """Try the task's edit again, and keep how it ended."""
    left = text_now.edited(duty.here.where, slug, duty.here.ports)
    duty.kept.ended((NAME, slug), duty.now, ran=not left)
    if left and waits(tasks.read(duty.state, slug)):
        duty.kept.texts[slug] = "; ".join(left)
    else:
        duty.kept.texts.pop(slug, None)


def waiting_of(duty: Duty) -> set[str]:
    """The tasks whose pull request is on record, in a landing that did not end, with a newer
    text that waits and no hold of a release."""
    records = duty.records().readable
    return {
        record.task.slug
        for record in records
        if waits(record) and text_now.proposed(record)
    }


def refusal_of(texts: dict[str, str]) -> Refusal:
    """The board's problem while a try still fails: each task with why."""
    pairs = sorted(texts.items())
    lines = (f"{slug}: {why}" for slug, why in pairs)
    listed = "; ".join(lines)
    return Refusal(
        "text-waits",
        "the newer text of a pull request waits for GitHub, and the merge agent's call to "
        f"the owner waits with it: {listed}",
        f"the board tries the edit again every {MINUTES} minutes",
    )


def tick(duty: Duty) -> None:
    """Try again each text that waits and is due; refused while one still fails, so the board
    shows why."""
    waiting = waiting_of(duty)
    for gone in set(duty.kept.texts) - waiting:
        duty.kept.texts.pop(gone)
    for task in sorted(waiting - duty.kept.running()):
        if due(duty, task):
            tried(duty, task)
    if duty.kept.texts:
        raise refusal_of(duty.kept.texts)
