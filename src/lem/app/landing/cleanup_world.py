"""`cleanup`: the world of `lem land clean` for a task whose cleanup needs no fetch and no forge
(`landing.md` E, "Clean, dropped or answered").

The cleanup of a dropped or answered task reads only the settings, origin's base, the worktree
and the branches (`model/landing/clean.py:ended`, `app/landing/clean.py:facts_of`). It fetches
nothing, since a fetch of an origin on GitHub asks GitHub too, and asks the forge nothing: so it
cleans where GitHub does not know the repository, or cannot be reached. The one fetch it may send
is the base's own: a part of a feature whose branch git never fetched looks for it there once
(`app/tasks/bases.py:on_origin`). A landed task's cleanup reads the whole world,
`app/landing/world.py:gather`.
"""

from typing import TYPE_CHECKING

from lem.app.landing.world import based, branches, in_worktree
from lem.app.tasks import where
from lem.model.landing import phases
from lem.model.landing import world as facts

if TYPE_CHECKING:
    from lem.app.wiring import Ports
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.store.places import Workspace


def empty_cleanup(
    workspace: Workspace, record: Record, now: Moment
) -> facts.World | None:
    """An ended task whose worktree and branch were never made needs no look at origin."""
    task = record.task
    if task.branch is not None or record.landing is not None:
        return None
    path = workspace.lem / where.WORKTREES / task.slug
    if path.exists() or path.is_symlink():
        return None
    return facts.World(
        rules=facts.Rules(base=""), branch="", base="", base_tree="", now=now
    )


def ended_cleanup(
    ports: Ports, workspace: Workspace, record: Record, now: Moment
) -> facts.World:
    """The world of a dropped or answered task's cleanup, from this machine's git alone:
    the settings, origin's base as last fetched, the worktree and the branches. A checkout
    with no origin base is no refusal here: no base is then shown to hold the branch, so it
    stays, and the worktree goes."""
    found = based(ports, workspace, record)
    base = ports.git.remote_head(workspace.checkout, found.base) or ""
    branch = where.branch(record)
    world = facts.World(
        rules=found,
        branch=branch,
        base=base,
        base_tree="",
        now=now,
    )
    world = in_worktree(ports, where.worktree(workspace, record.task.slug), world)
    return branches(ports, workspace.checkout, world)


def cleanup(
    ports: Ports, workspace: Workspace, record: Record, now: Moment
) -> facts.World | None:
    """The world of a cleanup that needs no fetch and no forge: an empty one for a task that
    never had a branch, git alone for one that ended; None for a landed task, whose cleanup
    reads `gather`."""
    empty = empty_cleanup(workspace, record, now)
    if empty is not None or record.task.status not in phases.ENDS:
        return empty
    return ended_cleanup(ports, workspace, record, now)
