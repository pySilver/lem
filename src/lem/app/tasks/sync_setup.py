"""`checks.setup` in a feature's worktree for its sync. Before the sync moves the worktree (a
fast-forward to origin's feature branch, or the merge of origin's base), the setup waits on the
feature's record when the worktree lacks either commit (`setup_mark.py`). The sync runs a setup
that waits before the checks of its merge, after the load gate (`sync_checks.py`), and before it
ends with nothing to push, and clears it once it passed, before the project's checks: a retry
after a red check runs no second setup, and a sync stopped or refused before the setup passed
leaves it for the next sync or for the feature's `lem land base`.

The commands are the main checkout's (`app/landing/world.py`, `rules`), so that a branch cannot
change them; with none, a setup that waits is cleared with nothing run. Each command's output goes
into `setup.log` of the feature's folder (`setup.py`).
"""

from typing import TYPE_CHECKING

from lem.app.landing import world
from lem.app.tasks import setup, setup_mark
from lem.model.task import sync_ends
from lem.store import places

if TYPE_CHECKING:
    from lem.app.tasks.sync_frame import Sync
    from lem.records.base import Sha


def marked(sync: Sync, start: Sha, base: Sha) -> None:
    """Before the move: a setup waits when the settings name one and the worktree's tip lacks
    origin's feature branch at `start` or origin's base at `base`."""
    git, where = sync.git, sync.place.worktree
    head = git.tip(where, "HEAD")
    if head is None or not world.rules(sync.workspace).setup:
        return
    if git.is_ancestor(where, start, head) and git.is_ancestor(where, base, head):
        return
    setup_mark.marked(sync.workspace, sync.place.slug, head)


def settled(sync: Sync) -> None:
    """Run a setup that waits in the feature's worktree, and clear it once it passed; refused
    at the first command that fails, with the setup still waiting."""
    workspace, slug = sync.workspace, sync.place.slug
    if not setup_mark.waiting(workspace, slug):
        return
    commands = world.rules(workspace).setup
    if commands:
        ran(sync, commands)
    setup_mark.cleared(workspace, slug)


def ran(sync: Sync, commands: setup.Commands) -> None:
    """Run `commands` in the feature's worktree; refused at the first that fails."""
    place = sync.place
    folder = places.task_folder(sync.workspace.state, place.slug)
    one = setup.failed(setup.ran_all(commands, place.worktree, folder))
    if one is not None:
        log = str(folder / setup.LOG)
        raise sync_ends.setup(place, one.command, one.exit, log)
