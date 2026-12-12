"""The explainer page a stop for the owner takes (`model/task/stop_pages.py`): the name the command
was given, checked against the task's folder.

A breaker's stop needs its page (`breaker`): with no name it is refused, or blocked in its place
when the skill that makes the page is not where Claude Code reads it
(`app/landing/explainer_files.py`, the rule of `lem doctor`'s row). A plan's wait takes a page
only when one is named (`plan`): with no name it goes with none, and no block, whether the skill
is installed or not (task 2 of `docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import explained
from lem.app.landing import explainer_files
from lem.kernel import clock
from lem.model.task import stop_pages

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.holds import Blocked
    from lem.records.task import Task


def breaker(
    folder: Path, checkout: Path, task: Task, name: str | None
) -> str | Blocked:
    """The page `name` the breaker's stop of `task` takes, its task's folder `folder`; or, with no
    name and the skill not installed in the repository of `checkout`, the block to write in the
    stop's place. Refused for no name with the skill installed, and for a name that is not a
    breaker's page in the folder."""
    if name is None:
        if explainer_files.skill_found(checkout):
            raise stop_pages.unnamed(task.slug)
        return stop_pages.block(task.slug, task.status, clock.now())
    return checked(folder, task, "breaker", name)


def plan(folder: Path, task: Task, name: str | None) -> str | None:
    """The page `name` the plan's wait of `task` takes, its task's folder `folder`, or None when
    it names none. Refused for a name that is not a plan's page in the folder."""
    if name is None:
        return None
    return checked(folder, task, "plan", name)


def checked(folder: Path, task: Task, kind: stop_pages.Stop, name: str) -> str:
    """The page `name` of the stop `kind` of `task`, refused when it is not a page of `kind` in
    the task's folder `folder`."""
    found = explained.found(folder, name)
    refused = stop_pages.refused(task.slug, kind, name, found=found)
    if refused is not None:
        raise refused
    return name
