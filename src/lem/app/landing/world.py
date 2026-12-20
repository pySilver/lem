"""`gather`: the world a landing step reads, fresh from git, the forge and the settings.

Origin is fetched first, from the main checkout, so origin's base and the task's branch there
are as they are now; the settings are read before the fetch, so that a read of the base's team
file that git cannot answer refuses the step with its repair (`settings/base.py`). The pull
request is the one on record, by its number, else every open one on the task's branch (a run
cut off after the forge made it wrote none down). An open pull request's world names the task
that holds the front of the merge line (`front_seen.py`). A feature's world holds its parts too
(`app/tasks/parts.py`), and every world the round of the explainer page of its tip
(`explainer_world.py`). The cleanup of a task that ended reads less, in
`app/landing/cleanup_world.py`.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import (
    base_seen,
    branch_checks,
    explainer_world,
    front_seen,
    item_carry,
    pull_identity,
    review_item,
    trim_carry,
)
from lem.app.landing.link_case import proved
from lem.app.landing.review_repair import gathered as repair_seen
from lem.app.tasks import bases, parts, where
from lem.model.landing import destination
from lem.model.landing import world as facts
from lem.settings.landing import landing_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.store.places import Workspace


def rules(workspace: Workspace) -> facts.Rules:
    """The settings a landing reads, from the main checkout: its team's file as the base has it
    (`settings/base.py`), so a task's branch cannot add a built file or change a command, and
    who merges as that file, the local and the developer's home file join
    (`settings.landing`)."""
    found = landing_of(workspace.checkout)
    team = found.team
    return facts.Rules(
        base=found.base,
        land=found.land,
        own_land=found.own_land,
        one_lab=team.branch.one_lab,
        fix_link_case=team.branch.fix_link_case,
        history=team.branch.history,
        protected=team.branch.protected,
        commands=team.checks.commands,
        serial=team.checks.serial,
        setup=team.checks.setup,
        built=dict(team.built),
    )


def land_now(workspace: Workspace, world: facts.World) -> facts.World:
    """`world` with who merges read again from the settings, and every other fact as it was
    gathered: the merge under its lock reads it last, after its reads of git and the forge
    (`merge_now.decided`). A line written after this read counts from the next merge."""
    found = landing_of(workspace.checkout)
    rules = replace(world.rules, land=found.land, own_land=found.own_land)
    return replace(
        world,
        rules=rules,
        link_case=world.link_case and found.team.branch.fix_link_case,
    )


def based(ports: Ports, workspace: Workspace, record: Record) -> facts.Rules:
    """The settings a landing reads, with the task's base: the one the landing recorded,
    else a part's feature branch, else the settings' (`bases.chosen`)."""
    return replace(rules(workspace), base=bases.chosen(ports.git, workspace, record))


def origin(
    ports: Ports, workspace: Workspace, record: Record, now: Moment
) -> facts.World:
    """The world of origin's base, before the worktree and the branches are read."""
    found = based(ports, workspace, record)
    git = ports.git
    base = git.remote_head(workspace.checkout, found.base)
    if base is None:
        raise destination.missing(found.base)
    return facts.World(
        rules=found,
        branch=where.branch(record),
        base=base,
        base_tree=git.tree(workspace.checkout, base),
        now=now,
    )


def in_worktree(ports: Ports, path: Path, world: facts.World) -> facts.World:
    """The worktree's facts: its tip and tree, clean, a rebase or a merge in progress,
    whether it holds origin's base (never, with no base) and, when it does not, whether git's
    merge of the tip onto it has a conflict. A worktree that is not there leaves them unset."""
    git = ports.git
    tip = git.tip(path, "HEAD") if path.is_dir() else None
    if tip is None:
        return world
    held, clash = base_seen.seen(git, path, world.base, tip)
    return replace(
        world,
        tip=tip,
        tree=git.tree(path, tip),
        clean=git.clean(path),
        rebasing=git.rebase_state(path) is not None,
        merging=git.merge_head(path) is not None,
        base_in_tip=held,
        base_conflict=clash,
    )


def branches(ports: Ports, checkout: Path, world: facts.World) -> facts.World:
    """Origin's task branch and the local one, and what holds each (origin's base holds
    nothing when there is none)."""
    git = ports.git
    remote = git.remote_head(checkout, world.branch)
    local = git.tip(checkout, f"refs/heads/{world.branch}")
    tip = world.tip
    return replace(
        world,
        remote=remote,
        remote_in_tip=bool(remote and tip and git.is_ancestor(checkout, remote, tip)),
        local=local,
        local_in_base=bool(
            local and world.base and git.is_ancestor(checkout, local, world.base)
        ),
    )


def gather(
    ports: Ports, workspace: Workspace, record: Record, now: Moment, *, fetch: bool
) -> facts.World:
    """The world now, for the task of `record`; with `fetch`, after a fetch of origin, and
    before it a read of the settings that is a check only: a repository git cannot read meets
    the settings' refusal, with git's words and its repair, and not the fetch's fault."""
    if fetch:
        landing_of(workspace.checkout)
        ports.git.fetch(workspace.checkout)
    world = origin(ports, workspace, record, now)
    path = where.worktree(workspace, record.task.slug)
    world = in_worktree(ports, path, world)
    world = branch_checks.gathered(ports.git, path, world)
    checked = record.landing.checked if record.landing else None
    world = item_carry.gathered(ports.git, path, checked, world)
    world = item_carry.filed(ports.git, path, record.landing, world)
    world = item_carry.proposed(ports.git, path, record.landing, world)
    world = review_item.gathered(ports.git, path, record, world)
    world = trim_carry.gathered(ports.git, path, record, world)
    world = repair_seen(ports.git, path, record, world)
    world = branches(ports, workspace.checkout, world)
    world = pull_identity.in_world(ports.forge, record, world)
    world = front_seen.gathered(workspace.state, record, world)
    world = explainer_world.gathered(workspace.state, record.task.slug, world)
    found = parts.seen(ports.forge, workspace.state, record, world)
    if found is not None:
        return replace(world, feature=found)
    return replace(world, link_case=proved(ports.git, path, record, world))
