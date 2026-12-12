"""`lem land answer SLUG --round N repair|merge|drop`: the owner's answer to the stop after
review rounds that keep leaving a must-fix
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 4).

Every answer first passes `model/landing/stop_answer.refused`: a task that ended, a stop that
waits on another round (`stale`), no stop, or another hold first is refused, and nothing is
written. Under its lock, each answer then takes the proof of the owner's word given after the
stop, his typed sentence or his reply that picks that answer (`owner_proof.stop_heard`;
`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 2, criterion 6): with
none, or one that does not hold, it is refused and nothing is written. The answer keeps his word
(`StopAnswer.proof`), and a drop's line in the journal names it. Then:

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

from lem.app.landing import (
    frame,
    owner_proof,
    review_repair,
    review_stop,
    say,
    stop_files,
    stop_merge,
    stop_tip,
)
from lem.app.tasks import drop_feature, release, where
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.model.landing import phases, review_run, stop_answer
from lem.records.landing.record import Landing
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.records.base import Moment
    from lem.records.landing.record import StopWord
    from lem.records.owner_word import OwnerWord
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


def heard_checked(
    record: Record, number: int, answer: StopWord, hear: owner_proof.Hear
) -> OwnerWord:
    """Refuse the `answer` for the round `number` as `checked` does, then give the owner's
    word for it after the stop, as `hear` checks it (`owner_proof.stop_heard`)."""
    checked(record, number, answer)
    return owner_proof.stop_heard(record, number, answer, hear)


def enveloped(outcome: object, line: str, *, following: Next | None = None) -> Envelope:
    """The answer's envelope, with its one line `line` for the session."""
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(outcome)),
        say=line,
        following=following,
    )


def manual_items(
    space: places.Workspace, record: Record, number: int, given: Ports | None
) -> tuple[str, ...]:
    """Find the round's items a builder committed, from local Git facts alone."""
    worktree = space.lem / where.WORKTREES / record.task.slug
    branch = record.task.branch
    if branch is None or not (worktree / ".git").exists():
        return ()
    git = (given or frame.bound(space)).git
    tip = git.tip(worktree, "HEAD")
    if tip is None or git.branch_of(worktree) != branch:
        return ()
    review = review_run.rounds(record.landing or Landing())[number - 1]
    return stop_tip.written_paths(
        git, worktree, record, (review, tip), allow_empty=True
    )


def repair_kept(
    space: places.Workspace,
    asked: tuple[str, int],
    given: Ports | None,
    hear: owner_proof.Hear,
    now: Moment,
) -> Record:
    """Under the task's step lock, keep the owner's "repair once more" to the stop of the
    round `asked` names, of its task, at `now`, with the proof of his word that `hear` checks,
    and the items a builder committed for that round (`manual_items`)."""
    slug, number = asked
    record = release.checked(space.state, slug)
    proof = heard_checked(record, number, "repair", hear)
    manual = manual_items(space, record, number, given)
    return tasks.update(
        space.state,
        slug,
        lambda _: stop_answer.repaired(record, number, now, manual=manual, proof=proof),
        record.revision,
    )


def repaired(
    space: places.Workspace,
    slug: str,
    number: int,
    given: Ports | None,
    hear: owner_proof.Hear,
) -> Envelope:
    """Keep the owner's "repair once more" to the stop of round `number`, with the proof of
    his word that `hear` checks, and lift its hold, under the task's step lock."""
    now = clock.now()
    with steps.step(space.state, slug, STEP, now):
        updated = repair_kept(space, (slug, number), given, hear, now)
    kept = (updated.landing or Landing()).answers[-1].kept_paths
    return enveloped(
        updated.task,
        REPAIRED.format(round=number) + stop_files.kept(kept),
        following=review_repair.following(space.state, updated),
    )


def merged(
    where: places.Workspace,
    slug: str,
    number: int,
    given: Ports | None,
    hear: owner_proof.Hear,
) -> Envelope:
    """Take the owner's "merge with the findings filed" to the stop of round `number`, with
    the proof of his word that `hear` checks, under the task's step lock; `given` are the
    ports a test holds."""
    now = clock.now()
    with steps.step(where.state, slug, STEP, now):
        record = release.checked(where.state, slug)
        proof = heard_checked(record, number, "merge", hear)
        updated = stop_merge.answered(where, record, number, given, (now, proof))
    return enveloped(updated.task, stop_files.said(updated, number))


def dropped(
    where: places.Workspace,
    slug: str,
    number: int,
    given: Ports | None,
    hear: owner_proof.Hear,
) -> Envelope:
    """Wait for the task's step lock without interrupting another step, then drop on the
    owner's answer to the stop of round `number`, with the proof of his word that `hear`
    checks, which the drop's line names; `given` are the ports a test holds."""
    checked(tasks.read(where.state, slug), number, "drop")
    now = clock.now()
    with steps.waited(where.state, slug, STEP, now):
        record = tasks.read(where.state, slug)
        line = drop_line(record, number, hear)
        record = release.checked(where.state, slug)
        moved = drop_feature.locked(where, record, line, given, now)
    if isinstance(moved, Envelope):
        return moved
    return enveloped(moved, dropped_said(record, number))


def drop_line(record: Record, number: int, hear: owner_proof.Hear) -> str:
    """The journal's line of the owner's drop at the stop of round `number`, with his word for
    it after the stop, as `hear` checks it; refused as `heard_checked` refuses."""
    proof = heard_checked(record, number, "drop", hear)
    return f"{DROP_LINE.format(number)}: {proof.line()}"


def dropped_said(record: Record, number: int) -> str:
    """The session's line of the task dropped at the stop of round `number`: its pull request
    stays open for the owner, or its branch keeps its commits."""
    pull = record.landing.pull if record.landing else None
    rest = NO_PULL if pull is None else OPEN_PULL.format(pull.url)
    return DROPPED.format(slug=record.task.slug, round=number) + rest


def run(
    folder: Path,
    slug: str,
    said: tuple[int, StopWord],
    given: Ports | None = None,
    *,
    hear: owner_proof.Hear = owner_proof.unheard,
) -> Envelope:
    """Take the owner's answer to the stop of a round of the task `slug` (`said`: the round's
    number and his answer), with the proof of his word that `hear` checks (none by default:
    refused); `given` are the ports a test holds."""
    number, answer = said
    space = places.workspace(folder)
    tasks.read(space.state, slug)
    if answer == "drop":
        return dropped(space, slug, number, given, hear)
    if answer == "repair":
        return repaired(space, slug, number, given, hear)
    return merged(space, slug, number, given, hear)
