"""The explainer page a stop for the owner takes, `lem decisions breaker` and `lem task plan-waits`
alike (`model/task/stop_pages.py`): the name the command was given, checked against the task's
folder, or the block in its place when no page is named and the skill that makes it is not where
Claude Code reads it (`app/landing/explainer_files.py`, the rule of `lem doctor`'s row).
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


def decided(
    folder: Path, checkout: Path, task: Task, kind: stop_pages.Stop, name: str | None
) -> str | Blocked:
    """The page `name` the stop `kind` of `task` takes, its task's folder `folder`; or, with no
    name and the skill not installed in the repository of `checkout`, the block to write in the
    stop's place. Refused for no name with the skill installed, and for a name that is not a
    page of `kind` in the folder."""
    if name is None:
        if explainer_files.skill_found(checkout):
            raise stop_pages.unnamed(task.slug, kind)
        return stop_pages.block(task.slug, kind, task.status, clock.now())
    found = explained.found(folder, name)
    refused = stop_pages.refused(task.slug, kind, name, found=found)
    if refused is not None:
        raise refused
    return name
