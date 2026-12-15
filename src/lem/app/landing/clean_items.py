"""The backlog items a dropped or answered task's branch adds that never landed, read at its
cleanup before the branch can go (`model/landing/clean_items.py`).

It reads the shas of the cleanup's own world (`app/landing/cleanup_world.py:ended_cleanup`):
the branch's tip, local else origin's copy, and origin's base as last fetched; what the branch
adds is what `branch_paths.between` gives from their merge base. It fetches nothing and does not
call `bases.chosen`, so a part whose feature ref is gone still cleans up.
"""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing.backlog import FOLDER
from lem.app.tasks import branch_paths
from lem.model.landing import clean_items, items, phases

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.model.landing.clean import Sweep
    from lem.model.landing.world import World
    from lem.ports.git import Git
    from lem.records.record import Record


def is_lost(git: Git, checkout: Path, changes: branch_paths.Changes, path: str) -> bool:
    """Whether `path` is a backlog item the branch adds and origin's base does not hold with
    the same text."""
    at_tip = git.show(checkout, changes.tip, path)
    if at_tip is None:
        return False
    if items.read(path, at_tip.decode("utf-8", "replace")) is None:
        return False
    at_since = git.show(checkout, changes.since, path)
    return clean_items.lost(at_tip, at_since, git.show(checkout, changes.base, path))


def unread_base(world: World) -> str:
    """Why origin's base does not read here: no base by name, or none on this machine."""
    name = world.rules.base
    if not name:
        return branch_paths.NO_BASE
    return branch_paths.base_gone(name)


def read(
    git: Git, checkout: Path, record: Record, world: World, sweep: Sweep
) -> clean_items.Unlanded | None:
    """The items the branch of the ended task of `record` adds that never landed; None for a
    landed task, a task with no branch here, and a branch that adds none."""
    held = clean_items.holder(world, sweep)
    tip = world.local or world.remote
    if record.task.status not in phases.ENDS or held is None or tip is None:
        return None
    named = clean_items.Unlanded(held_in=held, base=world.rules.base)
    if not world.base:
        return replace(named, unread=unread_base(world))
    changes = branch_paths.between(git, checkout, tip, world.base)
    if isinstance(changes, branch_paths.Unread):
        return replace(named, unread=changes.why)
    paths = lost_paths(git, checkout, changes)
    return replace(named, paths=paths) if paths else None


def lost_paths(
    git: Git, checkout: Path, changes: branch_paths.Changes
) -> tuple[str, ...]:
    """Each backlog item the branch adds that origin's base does not hold with its text."""
    folder = f"{FOLDER}/"
    return tuple(
        path
        for path in changes.paths
        if path.startswith(folder) and is_lost(git, checkout, changes, path)
    )


def told(envelope: Envelope) -> Envelope:
    """The envelope of `lem land clean` with the line that names the items that never
    landed, and the line on the task's own backlog item, when there is one."""
    if envelope.outcome is None:
        return envelope
    printed = msgspec.json.decode(envelope.outcome, type=clean_items.Outcome)
    lines = [
        line
        for line in (clean_items.said(printed.unlanded), printed.backlog_line)
        if line
    ]
    return replace(envelope, say="; ".join(lines)) if lines else envelope
