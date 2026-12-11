"""The change the owner answers at the review's stop
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 3): the diff of the commit the
stop's round reviewed against its merge base with origin's base, as `git diff` gives it, in
`stops/round-N.diff` of the task's folder, N being the round across the task.

The command that writes the stop's hold writes the file: `lem land read --record`, with the base
of the world it read (`review.taken`), and `lem land stop` when the file is not there (a round
that a build before this file recorded, or a hold a move cleared), with origin's base as last
fetched. The stop's message in the Inbox attaches it (`addons/inbox/stop_parts.py`), and the
stop's one line in the session names its path (`review_stop.line`), so that an answer in either
place has the change before it. A round reviewed one tip, so a file written once stays.
"""

from typing import TYPE_CHECKING

from lem.kernel import files
from lem.model.landing import review_run, review_stop
from lem.records.base import Frozen, Sha
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import Git
    from lem.records.record import Record

NAME = "stops/round-{0}.diff"
# What the file is, as the Inbox message names it.
WHAT = "the diff of that commit against the base"


class Answered(Frozen, frozen=True, kw_only=True):
    """The commit the owner answers at the stop: the round that reviewed it, and its tip."""

    round: int
    tip: Sha


def relative(number: int) -> str:
    """The path in the task's folder of the diff of round `number`."""
    return NAME.format(number)


def there(folder: Path, number: int) -> Path | None:
    """The diff of round `number` in the task's folder `folder`, when it is there."""
    path = folder / relative(number)
    return path if path.is_file() else None


def answered(record: Record) -> Answered | None:
    """The round of the stop whose hold is on the task now, and the tip it reviewed; None
    while no stop's hold of the round the stop waits on is on the task."""
    landing = record.landing or Landing()
    found = review_run.stop(landing)
    if found is None or review_stop.current(record.task, found) is None:
        return None
    reviewed = review_run.rounds(landing)[found.round - 1]
    return Answered(round=found.round, tip=reviewed.tip)


def written(git: Git, worktree: Path, base: str, folder: Path, record: Record) -> None:
    """Write the diff of the stop that holds `record` into the task's folder `folder`, from
    the worktree `worktree`, against the merge base of its tip with `base`, when the file is
    not there yet; nothing while no stop's hold is on the task."""
    found = answered(record)
    if found is None or there(folder, found.round) is not None:
        return
    since = git.merge_base(worktree, base, found.tip) or base
    body = git.patch(worktree, since, found.tip).encode()
    files.publish(folder / relative(found.round), body)


def said(folder: Path, record: Record) -> str | None:
    """The sentence of the session's line that names the commit of the stop that holds
    `record` and the path of its diff; None while no stop's hold is on the task or no diff is
    in the task's folder `folder`."""
    found = answered(record)
    path = None if found is None else there(folder, found.round)
    if found is None or path is None:
        return None
    return (
        f"Round {found.round} reviewed commit {found.tip}, the change the owner answers: "
        f"its diff against the base is {path}"
    )
