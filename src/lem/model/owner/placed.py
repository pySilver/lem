"""Which tasks a session holds by what Lem wrote into its own transcript, which stays after the
task's folder is gone (`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, task 4;
criterion 4, decision 8 of the ladder).

Lem names a session's task in two places of the session's transcript that no message the owner
types can write: the first prompt Lem opens it with, the launch line of a task's session (`Read
.../tasks/SLUG/session.md and follow it.`) or the brief of a brainstorm's companion (`Read
.../tasks/SLUG/brainstorm-brief.md and follow it.`), and the session-start hook's mark at each
start (`hooks/start_mark.py`). A name holds the
task of its slug only when its moment is not before that task's `opened`: after the wipe of an
ended task a new task may take its slug, and a name written before the new task opened names the
earlier task of that slug, gone, which no act names (`earlier`).

A name keeps its kind (`Named.brief`): a brainstorm's brief holds its task for the brainstorm's
own acts only, and a launch line or a mark for every act (`briefed`;
`docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md`, task 1, the join). The kind comes
from the adapter that read the name, and no record keeps it.

The owner's standing word for a merge needs a session that Lem placed as one with no task: its
transcript's first mark says so, the start of a conversation wrote it, it comes before any prompt
of whatever origin, and no launch line or mark names a task. A session with no mark at its first
start, as each one started before the mark, gives none, even when a later resume marks it.
"""

from typing import TYPE_CHECKING

from lem.records.base import Frozen, Moment, Slug

if TYPE_CHECKING:
    from collections.abc import Mapping


class Named(Frozen, frozen=True, kw_only=True):
    """A task that Lem named in the session's transcript, the moment it named it, and whether
    a brainstorm's brief named it (`brief`), not a launch line or a mark."""

    at: Moment
    task: Slug
    brief: bool = False


class Placing(Frozen, frozen=True, kw_only=True):
    """What Lem wrote into a session's transcript about its task: each task it named, in order,
    and whether the transcript's first mark, at its first start and before any prompt, is the
    mark of a session with no task (`free`)."""

    names: tuple[Named, ...] = ()
    free: bool = False


def earlier(slug: str) -> str:
    """How a refusal names the earlier task of the slug `slug`, which no act names."""
    return f"{slug} (an earlier task of that name, gone)"


def held(placing: Placing, opened: Mapping[str, Moment]) -> frozenset[str]:
    """The tasks the names of `placing` hold, where `opened` gives the moment each task that
    exists now opened: a name of a task that opened after it holds the earlier task of that
    slug, and a name of a task that does not exist holds that gone task."""
    return frozenset(task_of(name, opened) for name in placing.names)


def briefed(placing: Placing, opened: Mapping[str, Moment]) -> frozenset[str]:
    """The tasks of `held` that only a brainstorm's brief names: the session is that task's
    brainstorm companion, and no launch line or mark of it names the task."""
    briefs = {task_of(name, opened) for name in placing.names if name.brief}
    others = {task_of(name, opened) for name in placing.names if not name.brief}
    return frozenset(briefs - others)


def task_of(name: Named, opened: Mapping[str, Moment]) -> str:
    """The task the name `name` holds: the task of its slug, or the earlier, gone task of that
    slug when the task of the slug now opened after the name."""
    if name.task in opened and name.at < opened[name.task]:
        return earlier(name.task)
    return name.task
