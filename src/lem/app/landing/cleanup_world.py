"""`cleanup`: the world of `lem land clean` for a task whose cleanup needs no fetch and no forge
(`landing.md` E, "Clean, dropped or answered").

The cleanup of a dropped or answered task reads only the settings, origin's base, the worktree
and the branches (`model/landing/clean.py:ended`, `app/landing/clean.py:facts_of`). It fetches
nothing, since a fetch of an origin on GitHub asks GitHub too, and asks the forge nothing: so it
cleans where GitHub does not know the repository, or cannot be reached. Its base is taken by name
alone, with no look at origin: a part's is its feature's branch as the feature's record names it,
not `app/tasks/bases.py:on_origin`, which fetches. A landed task's cleanup reads the whole world,
`app/landing/world.py:gather`.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing.world import branches, in_worktree, rules
from lem.app.tasks import bases, where
from lem.kernel.errors import Refusal
from lem.model.landing import destination, phases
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
    found = ended_rules(workspace, record)
    base = found.base and ports.git.remote_head(workspace.checkout, found.base)
    base = base or ""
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


def ended_rules(workspace: Workspace, record: Record) -> facts.Rules:
    """The settings an ended task's cleanup reads, with its base by name alone: the one the
    landing recorded, else a part's feature branch as the feature's record names it, else the
    settings'. A part whose feature has no branch on record, or no record that reads, has no
    base: none is then shown to hold its branch, so the branch stays."""
    settled = rules(workspace)
    recorded = destination.recorded(record.landing)
    feature = record.task.part_of
    if recorded is not None:
        return replace(settled, base=recorded)
    if feature is None:
        return settled
    try:
        found = bases.feature_of(workspace, record.task.slug, feature)
    except Refusal:
        return replace(settled, base="")
    return replace(settled, base=found.branch or "")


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
