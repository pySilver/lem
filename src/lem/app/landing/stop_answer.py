"""`lem land answer SLUG --round N repair|merge|drop`: the owner's answer to the stop after review
rounds that keep leaving a must-fix. Every answer first passes
`model/landing/stop_answer.refused`: a task that ended, a stop that waits on another round
(`stale`), no stop, or another hold first is refused, and nothing is written. Under its lock,
each answer then takes the proof of the owner's word given after the stop, his typed sentence
or his reply that picks that answer (`owner_proof.stop_heard`): with none, or one that does not
hold, it is refused and nothing is written. The answer keeps his word (`StopAnswer.proof`), and
a drop's line in the journal names it. Repair lifts the hold, and its `say` tells the session
to start the fix of the open must-fix. Drop checks the round under the step lock, keeps the
answer with his whole message in the landing's record, shows only his quote in the journal, and
leaves the pull request open. Merge files each must-fix before it takes the approval
(`stop_merge.py`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    frame,
    owner_proof,
    review_stop,
    say,
    stop_files,
    stop_merge,
    stop_tip,
)
from lem.app.tasks import drop, drop_feature, release, where
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.model.landing import phases, review_run, stop_answer
from lem.records.landing.record import Landing, StopAnswer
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
# What comes after his Repair: the due step, which names the fix builder.
FIX_NEXT = (
    "the next step names the fix builder of the owner's Repair, with the round's review, its "
    "proposed fixes and his note, while the branch still holds the change the round reviewed"
)
DROPPED = "{slug} is dropped on the owner's answer at round {round}: "
OPEN_PULL = "its pull request {0} stays open for the owner to close."
NO_PULL = "it has no pull request, and its branch keeps its commits."
DROP_LINE = "the owner dropped it at the stop after review round {0}"
DROP: StopWord = "drop"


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
    record: Record, number: int, answer: StopWord, hear: owner_proof.StopHear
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
    hear: owner_proof.StopHear,
    now: Moment,
) -> Record:
    """Under the task's step lock, keep the owner's "repair once more" to the stop of the
    round `asked` names, of its task, at `now`, with the proof of his word and his note that
    `hear` checks, and the items a builder committed for that round (`manual_items`)."""
    slug, number = asked
    record = release.checked(space.state, slug)
    checked(record, number, "repair")
    heard = owner_proof.stop_words(record, number, "repair", hear)
    manual = manual_items(space, record, number, given)
    return tasks.update(
        space.state,
        slug,
        lambda _: stop_answer.repaired(
            record, number, now, manual=manual, heard=(heard.word, heard.words)
        ),
        record.revision,
    )


def repaired(
    space: places.Workspace,
    slug: str,
    number: int,
    given: Ports | None,
    hear: owner_proof.StopHear,
) -> Envelope:
    """Keep the owner's "repair once more" to the stop of round `number`, with the proof of
    his word and his note that `hear` checks, and lift its hold, under the task's step lock.
    What comes next is `lem land next`, which names the fix builder only while the branch
    still holds the stopped change (`review_fix.holds`), so one place gives the spawn."""
    now = clock.now()
    with steps.step(space.state, slug, STEP, now):
        updated = repair_kept(space, (slug, number), given, hear, now)
    kept = (updated.landing or Landing()).answers[-1].kept_paths
    return enveloped(
        updated.task,
        REPAIRED.format(round=number) + stop_files.kept(kept),
        following=Next(act="run", command=f"lem land next {slug}", why=FIX_NEXT),
    )


def merged(
    where: places.Workspace,
    slug: str,
    number: int,
    given: Ports | None,
    hear: owner_proof.StopHear,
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
    hear: owner_proof.StopHear,
) -> Envelope:
    """Wait for the task's step lock without interrupting another step, then drop on the
    owner's answer to the stop of round `number`, with the proof of his word that `hear`
    checks, which the drop's line names; `given` are the ports a test holds."""
    checked(tasks.read(where.state, slug), number, "drop")
    now = clock.now()
    with steps.waited(where.state, slug, STEP, now):
        said = drop_said(tasks.read(where.state, slug), number, hear, now)
        record = release.checked(where.state, slug)
        moved = drop_feature.locked(where, record, said, given, now)
    if isinstance(moved, Envelope):
        return moved
    return enveloped(moved, dropped_said(record, number))


def drop_said(
    record: Record, number: int, hear: owner_proof.StopHear, now: Moment
) -> drop.Answered:
    """The owner's drop at the stop of round `number` at `now`, with his word for it after
    the stop, as `hear` checks it: the journal's line and the answer the landing keeps;
    refused as `heard_checked` refuses."""
    proof = heard_checked(record, number, DROP, hear)
    answer = StopAnswer(round=number, answer=DROP, at=now, proof=proof)
    return drop.Answered(line=drop_line(number, proof), answer=answer)


def drop_line(number: int, proof: OwnerWord) -> str:
    """The journal's line of the owner's drop at the stop of round `number`, with the short
    line of his word for it, `proof`: the board and the comment on an issue show it."""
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
    hear: owner_proof.StopHear = owner_proof.unheard,
) -> Envelope:
    """Take the owner's answer to the stop of a round of the task `slug` (`said`: the round's
    number and his answer), with the proof of his word that `hear` checks (none by default:
    refused), and for a Repair his note beside it; `given` are the ports a test holds."""
    number, answer = said
    space = places.workspace(folder)
    tasks.read(space.state, slug)
    if answer == "drop":
        return dropped(space, slug, number, given, hear)
    if answer == "repair":
        return repaired(space, slug, number, given, hear)
    return merged(space, slug, number, given, hear)
