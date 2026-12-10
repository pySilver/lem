"""`lem land stop SLUG`: put back the hold of the stop after review rounds that keep leaving a
must-fix, under the task's step lock (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`,
task 2).

`lem land next` names it while the rule stops the task and its hold is not on the task: a move
cleared it, or the release before recorded the round that makes the stop, so that no write of
this release put the hold. It puts the hold back, in place of the owner's wait for his read of
the plan too, whose build waits for his answer to the stop, and does nothing else: the list of
reasons the pull request is not green at the stop stays as the round's write made it, and a round
whose write made none gets none (`model/landing/stop_list.py`); with the hold
of the stop's round already on the task it changes nothing; and it refuses when the rule does not
stop the task, or when another hold comes first (`model/landing/review_stop.refused`). The
hold's one place is the board's server's message in the owner's Inbox, so the command's `say` is
the one line the session shows, as `checks_repair.py`'s: the stop in plain words, each other reason
the pull request is not green on the stop's list in the words of the Inbox message
(`stop_list.said`), since his Merge typed in the session approves each of them, the commit the
stop's round reviewed with the path of its diff in the task's folder, which both commands that
write the hold write (`stop_diff.py`; `lem land stop` when the file is not there and the task's
worktree is), the board's address of the task's thread (`link`, which the command line reads),
and that he may type his answer in the session.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import say, stop_diff
from lem.app.tasks import bases, ports, release, where
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.model.landing import phases, review_stop, stop_list
from lem.model.owner import inbox_line
from lem.records.landing.record import Landing
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app import wiring
    from lem.app.landing import frame
    from lem.records.base import Moment
    from lem.records.record import Record

# The step's name on the task's step lock, which names its command.
STEP = "land stop"


def line(
    slug: str,
    why: str,
    link: str | None,
    diff: str | None = None,
    reasons: tuple[str, ...] = (),
) -> str:
    """The one line of the stop's wait, whose hold says `why`, with each other reason the pull
    request is not green on the stop's list in the words of the Inbox message (`reasons`,
    `stop_list.said`), the sentence `diff` that names the commit he answers and its diff's
    path (`stop_diff.said`), and the board's address `link` of its thread."""
    parts = [f"The landing of {slug} waits for the owner: {why}"]
    if reasons:
        listed = "; ".join(reasons)
        parts.append(f"The other reasons the pull request is not green: {listed}")
    if diff is not None:
        parts.append(diff)
    what = " ".join(inbox_line.sentence(one) for one in parts)
    return inbox_line.line(what, slug, link)


def said(folder: Path, slug: str, at: Moment, link: str | None) -> str | None:
    """The stop's one line when the write at `at` put the stop's hold on the task `slug`;
    None otherwise (`lem land read --record`)."""
    workspace = places.workspace(folder)
    record = tasks.read(workspace.state, slug)
    hold = review_stop.waiting(record.task)
    if hold is None or hold.since != at:
        return None
    return told(workspace, record, link)


def told(workspace: places.Workspace, record: Record, link: str | None) -> str | None:
    """The stop's one line while its hold is on the task of `record`, with each other reason
    on the stop's list, which his Merge typed in the session approves too, and the commit he
    answers and its diff's path when the diff is in the task's folder; None with no such
    hold."""
    hold = review_stop.waiting(record.task)
    if hold is None:
        return None
    slug = record.task.slug
    named = stop_diff.said(places.task_folder(workspace.state, slug), record)
    listed = stop_list.current(record.landing or Landing())
    return line(slug, hold.why, link, named, stop_list.said(record, listed))


def diffed(context: frame.Context, record: Record) -> None:
    """Write the diff of the stop whose hold the write of a round put on `record`, against
    origin's base of the world the step read (`lem land read --record`)."""
    stop_diff.written(
        context.ports.git, context.worktree, context.world.base, context.folder, record
    )


def unbased(workspace: places.Workspace, record: Record, bound: wiring.Ports) -> None:
    """Write the diff of the stop that holds `record` when it is not in the task's folder,
    against origin's base as last fetched (`lem land stop`); nothing without the task's
    worktree or that base."""
    slug, git = record.task.slug, bound.git
    worktree = where.worktree(workspace, slug)
    if not worktree.is_dir():
        return
    base = git.remote_head(workspace.checkout, bases.by_name(workspace, record))
    if base is None:
        return
    folder = places.task_folder(workspace.state, slug)
    stop_diff.written(git, worktree, base, folder, record)


def unlanded(record: Record) -> bool:
    """Whether a move took the task out of its landing while the rule stops it, so that the
    stop's own commands, `lem land stop` and `lem land answer`, take it past
    `phases.settled`, which names the stop: its hold goes back and the owner's answer lifts
    it."""
    status = record.task.status
    if status in phases.LANDS or status in phases.ENDS:
        return False
    return review_stop.stopped(record, out=True) is not None


def put(record: Record, now: Moment) -> Record:
    """The record with the stop's hold back; the refusal when the landing names another
    step from the record alone, the rule does not stop the task, or another hold comes
    first."""
    early = None if unlanded(record) else phases.settled(record)
    if early is not None:
        raise say.not_due(record.task.slug, "stop", early)
    refusal = review_stop.refused(record)
    if refusal is not None:
        raise refusal
    return review_stop.blocked(record, now)


def run(
    folder: Path,
    slug: str,
    link: str | None = None,
    bound: wiring.Ports | None = None,
) -> Envelope:
    """Put the stop's hold back on the task `slug`, and write the diff of its round when it
    is not there, with the ports `bound` (those of the workspace when None), with the board's
    address `link` of the task's thread in the line."""
    workspace = places.workspace(folder)
    tasks.read(workspace.state, slug)
    now = clock.now()
    with steps.step(workspace.state, slug, STEP, now):
        record = release.checked(workspace.state, slug)
        updated = put(record, now)
        if updated is not record:
            updated = tasks.update(
                workspace.state, slug, lambda _: updated, record.revision
            )
        unbased(workspace, updated, bound or ports.bound(workspace))
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(updated.task)),
        say=told(workspace, updated, link),
    )
