"""The refusals of a cleanup that the worktree itself holds (changes of its own, in use, or a
registration of git elsewhere: `model/landing/clean.py`, `Facts.held`), read from this machine's
git alone, with no fetch and no look at the forge (`cleanup_world.ended_cleanup`): the board
server's cleanup reads them first, so that one that stays costs no network at each try."""

from typing import TYPE_CHECKING

from lem.app.landing import clean, cleanup_world, frame
from lem.kernel import clock
from lem.model.landing.clean import Facts
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path


def held(folder: Path, slug: str) -> None:
    """Raise the refusal that the task's worktree holds, if any."""
    context = local(places.workspace(folder), slug)
    refusal = clean.place_facts(context, Facts()).held(slug, context.world)
    if refusal is not None:
        raise refusal


def local(workspace: places.Workspace, slug: str) -> frame.Context:
    """The context of the task's cleanup, its world from this machine's git alone."""
    record = tasks.read(workspace.state, slug)
    ports = frame.bound(workspace)
    world = cleanup_world.ended_cleanup(ports, workspace, record, clock.now())
    return frame.Context(ports=ports, workspace=workspace, record=record, world=world)
