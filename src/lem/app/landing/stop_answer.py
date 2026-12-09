"""`lem land answer SLUG --round N repair|merge|drop`: the owner's answer to the stop after
review rounds that keep leaving a must-fix
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 4).

Every answer first passes `model/landing/stop_answer.refused`: a task that ended, a stop that
waits on another round (`stale`), no stop, or another hold first is refused, and nothing is
written. Then:

- "repair" keeps the answer against its round and lifts the stop's hold, in one write under the
  task's step lock. The session starts the fix of the open must-fix before the next review
  (`stages/land-repair.md`, step 5).
- "drop" drops the task through the owner's drop of `lem task move SLUG dropped`
  (`app/tasks/drop_feature.py`). It checks the round under the step lock before dropping the
  task or its parts. Its pull request stays open for the owner to close. The stop's hold lets a
  drop through (`table.held_refusal`). It keeps no answer: the journal names the round.
- "merge" (merge with the findings filed) files each must-fix of the round as a backlog item,
  commits and pushes them, and only then keeps the answer, under the task's step lock
  (`app/landing/stop_merge.py`); a step that fails keeps no answer, writes the stop's hold
  again with its refusal, and is refused.

Its `say` is the one line the session shows.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import review_files, review_stop, say, stop_files, stop_merge
from lem.app.tasks import drop_feature, release
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.model.landing import phases, stop_answer
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.records.landing.record import StopWord
    from lem.records.record import Record

# The step's name on the task's step lock: the command, in the words of the stop's `fix`.
STEP = "land answer SLUG --round N repair|merge|drop"
REPAIRED = (
    "The owner answered repair once more at round {round}. Start the fix of the open "
    "must-fix before the next review."
)
DROPPED = "{slug} is dropped on the owner's answer at round {round}: "
OPEN_PULL = "its pull request {0} stays open for the owner to close."
NO_PULL = "it has no pull request, and its branch keeps its commits."
DROP_LINE = "the owner dropped it at the stop after review round {0}"


def checked(record: Record, number: int, answer: StopWord) -> None:
    """Refuse the `answer` for the round `number` when the landing names another step from
    the record alone, or the stop takes no such answer for that round now."""
    early = None if review_stop.unlanded(record) else phases.settled(record)
    if early is not None:
        raise say.not_due(record.task.slug, "answer", early)
    refusal = stop_answer.refused(record, number, answer)
    if refusal is not None:
        raise refusal


def enveloped(outcome: object, line: str, *, following: Next | None = None) -> Envelope:
    """The answer's envelope, with its one line `line` for the session."""
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(outcome)),
        say=line,
        following=following,
    )


def repair_next(state: Path, record: Record, number: int) -> Next:
    """The repair job and the report of the stopped round, if identified."""
    folder = places.task_folder(state, record.task.slug)
    report = review_files.report(folder, record, number)
    if report is None:
        return Next(
            act="spawn",
            job="fix of a review's findings",
            why=f"Lem could not identify the report for round {number}.",
        )
    return Next(
        act="spawn", job="fix of a review's findings", paths=(str(folder / report),)
    )


def repaired(state: Path, slug: str, number: int) -> Envelope:
    """Keep the owner's "repair once more" to the stop of round `number`, and lift its
    hold, under the task's step lock."""
    now = clock.now()
    with steps.step(state, slug, STEP, now):
        record = release.checked(state, slug)
        checked(record, number, "repair")
        following = repair_next(state, record, number)
        updated = tasks.update(
            state,
            slug,
            lambda _: stop_answer.repaired(record, number, now),
            record.revision,
        )
    line = REPAIRED.format(round=number)
    return enveloped(
        updated.task, line + stop_files.kept(record, number), following=following
    )


def merged(
    where: places.Workspace, slug: str, number: int, given: Ports | None
) -> Envelope:
    """Take the owner's "merge with the findings filed" to the stop of round `number`, under
    the task's step lock; `given` are the ports a test holds."""
    now = clock.now()
    with steps.step(where.state, slug, STEP, now):
        record = release.checked(where.state, slug)
        checked(record, number, "merge")
        updated = stop_merge.answered(where, record, number, given, now)
    return enveloped(updated.task, stop_files.said(updated, number))


def dropped(
    where: places.Workspace, slug: str, number: int, given: Ports | None
) -> Envelope:
    """Wait for the task's step lock without interrupting another step, then drop on the
    owner's answer to the stop of round `number`; `given` are the ports a test holds."""
    checked(tasks.read(where.state, slug), number, "drop")
    now = clock.now()
    with steps.waited(where.state, slug, STEP, now):
        record = tasks.read(where.state, slug)
        checked(record, number, "drop")
        record = release.checked(where.state, slug, ends=True)
        moved = drop_feature.locked(where, record, DROP_LINE.format(number), given, now)
    if isinstance(moved, Envelope):
        return moved
    pull = record.landing.pull if record.landing else None
    rest = NO_PULL if pull is None else OPEN_PULL.format(pull.url)
    return enveloped(moved, DROPPED.format(slug=slug, round=number) + rest)


def run(
    folder: Path, slug: str, number: int, answer: StopWord, given: Ports | None = None
) -> Envelope:
    """Take the owner's `answer` to the stop of round `number` of the task `slug`; `given`
    are the ports a test holds for a drop or a merge."""
    where = places.workspace(folder)
    tasks.read(where.state, slug)
    if answer == "drop":
        return dropped(where, slug, number, given)
    if answer == "repair":
        return repaired(where.state, slug, number)
    return merged(where, slug, number, given)
