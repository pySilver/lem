"""A duty of the board server: the edit of a pull request's text that failed, tried again
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, decision 30 of the task's record).

A command that writes a decision taken for the owner (by Lem or by any level of the ladder but his)
while a pull request is on record edits its text at once, and a failed edit leaves the newer text
waiting on record (`text_waits`, `app/landing/text_now.py`). While it waits, the merge agent's call
to the owner waits too (`model/owner/merge_calls.calling`), so the edit must not wait for a session
that may never come. So for each task whose pull request is on record with a text that waits, the
server tries the edit again, by `text_now.edited`, as the command did: at once, and after a failure
once at each look at the forge (`forge_open.LOOK_SECONDS`). The edit writes the task's record at
the revision it read under the record's lock (`frame.Context.write`), so a session's edit at the
same moment makes one of the two stale, and that one is tried again. Never for a task whose merge
this server runs: the merge's own steps edit its text. A retry that fails is the board's problem
until a try holds.

Never for a task that the hold of a release keeps (`model/landing/waits_for.py`), which a try
puts when the merge's lines alone are over GitHub's limit: the same Lem builds the same lines,
and the hold is the owner's one row of it, so the problem names no such task. A newer Lem lifts
the hold at the read of the record, and the next look tries the edit again: the step again after
the release (`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, task 2).
"""

from typing import TYPE_CHECKING

from lem.app.landing import text_now
from lem.app.owner import forge_open
from lem.board.duties import forge_look
from lem.kernel.errors import Refusal
from lem.model.landing import waits_for
from lem.store import survey, tasks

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
    records = survey.records(duty.state).readable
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
