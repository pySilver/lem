"""The owner's drop of a task, from any status that is not ended.

It reads the record, stops the task's checks when they run, waits for the landing's step lock,
and reads the record again under it. When the forge merged the task's pull request into its base
meanwhile, the drop is refused and the task lands; else the task is `dropped`, and its pull
request stays open for the owner. A drop on the owner's answer at the review's stop
(`Answered`) keeps that answer in the landing's record in the same write as the move.

The drop of a feature, which drops each of its parts that has not ended first, each through
`dropped`, is `drop_feature.py`'s.
"""

import os
import signal
from typing import TYPE_CHECKING, NamedTuple

from msgspec.structs import replace

from lem.app.tasks import drop_pull, move_state, ports, release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.task import holds, table
from lem.records.landing.record import Landing, StopAnswer
from lem.store import places, steps, tasks

DROPPED = "dropped"
# The drop's name on the task's step lock, which names its command.
STEP = "task move SLUG dropped"

if TYPE_CHECKING:
    from lem.app.wiring import Ports
    from lem.records.base import Moment
    from lem.records.record import Record


class Answered(NamedTuple):
    """A drop on the owner's answer at the review's stop: the journal's line, which shows only
    the quote of his word, and his answer with his whole message, for the landing's record."""

    line: str
    answer: StopAnswer


# Why a task is dropped: the journal's line, or a drop on his answer at the review's stop.
type Said = str | Answered


def line_of(said: Said) -> str:
    """The journal's line of a drop."""
    return said if isinstance(said, str) else said.line


def kept(record: Record, said: Said) -> Record:
    """The record with the owner's answer of `said` added to its landing's answers; as it is
    for a drop with no answer."""
    if isinstance(said, str):
        return record
    landing = record.landing or Landing()
    answers = (*landing.answers, said.answer)
    return replace(record, landing=replace(landing, answers=answers))


def stop_checks(where: places.Workspace, slug: str) -> None:
    """Stop the task's checks when they run: a term to the step that holds the lock for
    them, whose handler stops its commands and lets the lock go."""
    path = places.task_folder(where.state, slug) / steps.LOCK
    holder = steps.holder_of(path)
    if holder is not None and holder.step == "checks":
        try:
            os.kill(holder.pid, signal.SIGTERM)
        except ProcessLookupError:
            return


def merged_refusal(
    given: Ports | None, where: places.Workspace, record: Record
) -> None:
    """Refuse the drop of a task the forge merged into its recorded base. Under the step
    lock, keep a recovered pull request number so `merged` can finish the landing."""
    landing, slug = record.landing, record.task.slug
    if landing is None or (landing.pull is None and landing.pushed is None):
        return
    bound = given or ports.bound(where)
    if landing.merged is None and not drop_pull.merged(bound, where, record, landing):
        return
    raise Refusal(
        "merged",
        f"the forge merged the pull request of {slug} into its base while the drop waited: "
        "only such a merge defeats a drop, and the task lands",
        f"lem land merged {slug}",
    )


def checked(record: Record) -> None:
    """Refuse the drop when the task of `record` cannot move to dropped."""
    refused = table.refusal(record.task, DROPPED, None)
    if refused is not None:
        raise refused


def locked(
    where: places.Workspace,
    record: Record,
    said: Said,
    given: Ports | None,
    now: Moment,
) -> table.Moved:
    """Drop a task that the caller read under its step lock, with the line of `said` and the
    owner's answer it carries, in one write."""
    checked(record)
    merged_refusal(given, where, record)
    slug = record.task.slug
    worktree = move_state.gathered(where, slug)
    tasks.update(
        where.state,
        slug,
        lambda before: move_state.noted(
            holds.moved(
                kept(before, said), status=DROPPED, line=line_of(said), now=now
            ),
            worktree,
        ),
        record.revision,
    )
    return table.Moved(slug=slug, was=record.task.status, status=DROPPED)


def dropped(
    where: places.Workspace, slug: str, line: str, given: Ports | None = None
) -> table.Moved:
    """Drop the task `slug` with the owner's reason `line`; `given` are the ports a test
    holds."""
    checked(release.checked(where.state, slug))
    stop_checks(where, slug)
    now = clock.now()
    with steps.waited(where.state, slug, STEP, now):
        return locked(where, tasks.read(where.state, slug), line, given, now)
