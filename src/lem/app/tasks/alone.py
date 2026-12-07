"""`lem task alone SLUG [--plan-only]` and `lem task with-me SLUG`: the owner's word on one task,
or on a feature and each of its parts that did not end
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criteria 1, 3, 5 and 6, task 1).

Whether the task's plan is committed (on record, or in its branch at the path of `lem task
plan-file SLUG`, as a restart of its lead reads it before the record says so), or the task is on
the fast track, which has no plan, is read before the write and goes with the word
(`plan_committed`); the word keeps his "plan only" as he said it, and the write chooses on the
record it changes, under its lock (`model/task/alone_word.py`). So "go alone, plan only" on a task
with no stop whose plan is committed works as "go alone"; on a task with a stop it keeps that
stop. A later "go alone" clears the stop his "go alone, plan only" set, so the task runs to a
pull request, and keeps a stop he asked for at the open
(`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, task 1). The line for the owner
says which, from what the one write did to the task (`alone_one.Went`); a word that wrote
nothing, on a task that waits at its plan with no stop, says that Lem woke its session to build
it (`alone_wake.unwritten`). When Lem could neither wake nor open a session of such a task, the
line says so, with the terminal's or the refusal's words (`alone_wake.Roused.stranded`), and ends
with the refusal's fix (`stranded_fix`): for no workspace of agterm, `lem session open SLUG` in a
session of agterm whose folder is in the repository. After a fault of the terminal
(`Unanswered`) or no list of agterm's sessions (`app/sessions/seen.py`, `Unlisted`), which may
pass, it says that his same word again wakes or opens one. On a feature, a refusal of the feature
itself refuses the word; a part whose merge went its way is named in the line and keeps its
record.
"""

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app import task_reads
from lem.app.tasks import alone_one, alone_parts, plans, release
from lem.model.task import alone_word, claim, feature_parts
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record
    from lem.records.task import Task

ALONE = (
    "{slug} goes alone: Lem takes the recommended option of each question for the owner, and "
    "the merge is his."
)
WITH_ME = (
    "{slug} asks the owner again: the options Lem took stay, and the merge stays his."
)
OLDER = (
    "{slug} has a newer word of the owner's on record, and this one changes nothing."
)
# A word that changed nothing on record, on a task that waits at its plan with no stop after it:
# the same word run again after a fault of the wake, or one older than the word on record.
WAITS = (
    "{slug} has this word of the owner's or a newer one on record, and its plan waits with no "
    "stop after it"
)
ROUSED = f"{WAITS}: Lem woke its session to build it."
# Lem could neither wake nor open a session of a task that waits at its plan, and saw no live
# session for the board's server to wake again (`alone_wake.Roused.stranded`): the refusal's fix,
# or, after a fault of the terminal or no list of its sessions, which may pass, `AGAIN`.
STRANDED = " Lem could not wake or open a session of {slug} ({said}): {way_on}."
AGAIN = "the owner's same word again wakes or opens one"
PLAN_TAKEN = (
    " Its plan is committed, or it is on the fast track, so go alone, plan only works as go "
    "alone."
)
STOP_GONE = (
    " Its stop after the plan, which go alone, plan only set, is gone: it runs to a pull "
    "request."
)
STOP_STAYS = (
    ' It still stops after its plan for the owner\'s read: "build it" builds it.'
)
PAST_MERGE = " The merge of {listed} went its way, and the word changes nothing there."
ENDED = " {listed} ended, and the word changes nothing there."


class Said(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The word on each task it reached, the parts whose merge went its way, the parts that
    ended (dropped or answered) after the read of the parts, and what it did to the task's stop
    after the plan: a "plan only" works as "go alone" (`plan_taken`), the stop his "go alone,
    plan only" set is gone (`stop_cleared`), or a stop stays (`stop_stays`)."""

    word: str
    tasks: tuple[alone_one.Went, ...]
    past_merge: tuple[str, ...] = ()
    ended: tuple[str, ...] = ()
    plan_taken: bool = False
    stop_cleared: bool = False
    stop_stays: bool = False

    def stop_line(self) -> str:
        """The sentence on the task's stop after the plan, or none."""
        if self.stop_cleared:
            return STOP_GONE
        if self.stop_stays:
            return STOP_STAYS
        if self.plan_taken:
            return PLAN_TAKEN
        return ""

    def stranded_line(self) -> str:
        """A sentence for each task whose session Lem could neither wake nor open, or none."""
        return "".join(
            STRANDED.format(
                slug=one.task, said=one.stranded, way_on=one.stranded_fix or AGAIN
            )
            for one in self.tasks
            if one.stranded is not None
        )


def on_branch(reach: Reach, task: Task) -> bool:
    """Whether the task's branch holds its plan, at the path `lem task plan-file SLUG` gives."""
    if task.branch is None:
        return False
    named = plans.plan_file(reach.here.where, task.slug, None)
    path = str(PurePosixPath(named.found or named.path))
    git, checkout = reach.here.ports.git, reach.here.where.checkout
    return git.show(checkout, task.branch, path) is not None


def planned(reach: Reach, record: Record) -> bool:
    """Whether the task's plan is committed, or the task is on the fast track, which has none."""
    task = record.task
    small = task.shape is not None and task.shape.track == "small"
    return small or task.plan is not None or on_branch(reach, task)


def reached(reach: Reach, record: Record) -> tuple[str, ...]:
    """The task, and for a feature each of its parts that did not end, in their order."""
    records = task_reads.surveyed(reach.here.where.state).records
    parts = feature_parts.parts_of(record.task, (one.task for one in records))
    going = (one.slug for one in parts if one.status not in claim.ENDED)
    return (record.task.slug, *going)


def said(reach: Reach, slug: str, word: alone_word.Word) -> Said:
    """Say the word on the task `slug`, and on each part of it that did not end: a refusal of
    the task itself refuses the word."""
    record = release.checked(reach.here.where.state, slug)
    word = replace(word, plan_committed=word.plan_only and planned(reach, record))
    targets = reached(reach, record)
    first = alone_one.gone(reach, targets[0], word)
    went = (
        first,
        *(alone_parts.part_went(reach, one, word) for one in targets[1:]),
    )
    return Said(
        word=word.said,
        tasks=tuple(one for one in went if not isinstance(one, alone_parts.Past)),
        past_merge=alone_parts.named(went, ended=False),
        ended=alone_parts.named(went, ended=True),
        plan_taken=first.plan_taken,
        stop_cleared=first.stop_cleared,
        stop_stays=first.stop_stays,
    )


def unchanged_line(slug: str, done: Said) -> str:
    """The line after a word that changed no task: its session woken or opened, no session
    of a task that waits at its plan took it, or an older word."""
    if any(one.woke or one.opened for one in done.tasks):
        return ROUSED.format(slug=slug)
    if any(one.stranded is not None for one in done.tasks):
        return f"{WAITS.format(slug=slug)}."
    return OLDER.format(slug=slug)


def line(slug: str, done: Said) -> str:
    """The line for the owner after his word."""
    if not any(one.changed for one in done.tasks):
        return unchanged_line(slug, done) + done.stranded_line()
    said_line = (WITH_ME if done.word == "with-me" else ALONE).format(slug=slug)
    said_line += done.stop_line()
    if done.past_merge:
        said_line += PAST_MERGE.format(listed=", ".join(done.past_merge))
    if done.ended:
        said_line += ENDED.format(listed=", ".join(done.ended))
    return said_line + done.stranded_line()
