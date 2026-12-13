"""Which other tasks `lem task overlaps` reads, and which of their paths meet the PATHs of the call
(`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, task 1).

A PATH may be written as Git names it, with `./` before it, or as an absolute path under the
worktree the call runs in; `git_form` turns each into the path from the worktree's top before the
match, and refuses the whole call for one that leaves the worktree. A relative PATH counts from the
top, whatever folder the call runs in, as Git names a path: a `./` from a subfolder would make one
PATH name two files by where the call runs. `./` and empty steps go, `..` steps fold, a final `/`
stays, and the top itself (`.`, `./`) is a folder that every path lies under.

A path meets a PATH when it is that PATH or lies under it, as Git's pathspec reads it: under a
PATH that ends in `/`, and under one with no final slash only past a `/`, so `shop/export` meets
neither `shop/export.py` nor `shop/exports/x.py`. No disk and no index is read.

The tasks read are the other ones that did not end and have a branch, but the feature the task is
a part of. A queued or shaping task whose branch does not read has no branch yet (`uncut`): its
open named the branch, and no worktree made it.
"""

from functools import partial, reduce
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.task import claim

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.record import Record
    from lem.records.task import Task

# The PATHs of a call, or the paths a branch changes, each from the top of the checkout.
type Paths = tuple[str, ...]

# The statuses before `lem task worktree` makes a task's branch, for a task whose open named it.
UNCUT = frozenset(("queued", "shaping"))


# The steps of a PATH that name the folder they are in.
STAY = frozenset(("", "."))

# The steps of a PATH kept from the worktree's top so far, or None once a `..` left the top.
type Kept = tuple[str, ...] | None


def outside(asked: str, worktree: str) -> Refusal:
    """The refusal of a call whose PATH `asked` leaves the worktree `worktree`."""
    return Refusal(
        "path-outside",
        f"{asked} is outside the worktree {worktree}",
        "write each PATH as Git names it, from the worktree's top: shop/export.py",
    )


def stepped(kept: Kept, step: str) -> Kept:
    """The steps `kept` from the top after one more `step`: none for an empty step or `.`, one
    back for `..`, and None once a `..` has left the top."""
    if kept is None or step in STAY:
        return kept
    if step == "..":
        return kept[:-1] if kept else None
    return (*kept, step)


def git_form(asked: str, steps: str, worktree: str) -> str:
    """The PATH `asked` as Git names it, from `steps`, its part below the top of `worktree`: `./`
    and empty steps go, `..` steps fold, a final `/` stays, and the top is the empty path;
    refused when a `..` leaves the top."""
    kept = reduce(stepped, steps.split("/"), ())
    if kept is None:
        raise outside(asked, worktree)
    folded = "/".join(kept)
    if folded and steps.endswith("/"):
        return f"{folded}/"
    return folded


def meets(asked: str, path: str) -> bool:
    """Whether `path` is the PATH `asked` or lies under it: under the top (the empty PATH) and
    under a PATH that ends in `/` by its start, under any other past a `/`."""
    if not asked or asked.endswith("/"):
        return path.startswith(asked)
    return path == asked or path.startswith(f"{asked}/")


def met_by(asked: Paths, path: str) -> bool:
    """Whether `path` meets one of the PATHs `asked`."""
    return any(meets(one, path) for one in asked)


def common(asked: Paths, changed: Paths) -> Paths:
    """The paths of `changed` that meet one of the PATHs `asked`, in their order."""
    held = partial(met_by, asked)
    return tuple(filter(held, changed))


def uncut(task: Task) -> bool:
    """Whether the branch of `task` may not be made yet: `lem task open --branch NAME` records
    the branch at the open, and `lem task worktree` makes it later, at the start of the build
    or of the fast track, so a queued or shaping task whose branch does not read has none yet."""
    return task.status in UNCUT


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
