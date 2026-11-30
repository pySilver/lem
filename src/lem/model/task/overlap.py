"""Which other tasks `lem task overlaps` reads, and which of their paths meet the PATHs of the call
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, task 1).

A path meets a PATH when it is that PATH, or lies under it when the PATH ends in `/`: a plan names
files, and a folder matched without its slash would name `shop/export.py` for a plan that names
`shop/exports/`. The tasks read are the other ones that did not end and have a branch, but the
feature the task is a part of.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.model.task import claim

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.record import Record
    from lem.records.task import Task

# The PATHs of a call, or the paths a branch changes, each relative to the checkout.
type Paths = tuple[str, ...]


def meets(asked: str, path: str) -> bool:
    """Whether `path` is the PATH `asked`, or lies under it when `asked` ends in `/`."""
    if asked.endswith("/"):
        return path.startswith(asked)
    return path == asked


def met_by(asked: Paths, path: str) -> bool:
    """Whether `path` meets one of the PATHs `asked`."""
    return any(meets(one, path) for one in asked)


def common(asked: Paths, changed: Paths) -> Paths:
    """The paths of `changed` that meet one of the PATHs `asked`, in their order."""
    held = partial(met_by, asked)
    return tuple(filter(held, changed))


def open_other(slug: str, task: Task) -> bool:
    """Whether `task` is another task than `slug` that did not end and has a branch."""
    if task.slug == slug or task.branch is None:
        return False
    return task.status not in claim.ENDED


def open_others(slug: str, records: Iterable[Record]) -> tuple[Record, ...]:
    """The records of the other tasks read for the task `slug`: each that did not end and
    has a branch, but the feature `slug` is a part of, whose branch is the part's base and
    holds the work its other parts merged."""
    listed = tuple(records)
    features = (one.task.part_of for one in listed if one.task.slug == slug)
    feature = next(features, None)
    return tuple(
        one for one in listed if open_other(slug, one.task) and one.task.slug != feature
    )
