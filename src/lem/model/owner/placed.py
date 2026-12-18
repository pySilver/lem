"""Which tasks a session holds by what Lem wrote into its own transcript, which stays after the
task's folder is gone.

Read the task from the opening prompt for a session or brainstorm and the hook's marks
(`hooks/start_mark.py`). Those places are outside the owner's typed messages. Reject names
before `opened` since a new task can reuse a slug (`earlier`).

A name keeps its kind (`Named.brief`): a brainstorm's brief holds its task for the brainstorm's
own acts only, and a launch line or a mark for every act (`briefed`). The kind comes from the
adapter that read the name, and no record keeps it.

His standing merge word needs a first start mark before any prompt that says no task, and no
task named later. A resume cannot supply a missing first mark.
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
