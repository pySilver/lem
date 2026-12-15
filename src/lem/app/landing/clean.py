"""`lem land clean`: what a task that ended leaves goes, each only as `model/landing/clean.py`
allows, and the landing ends. A dropped or answered task's result names the backlog items its
branch adds that never landed (`app/landing/clean_items.py`), read before the branch can go.

The task's probes (`app/tasks/probes.py`) go first, by the removal of `lem probe remove`
(`app/tasks/probes_gone.py`): a probe that stays refuses the clean with that removal's refusal,
nothing else is removed, and the cleanup stays due.

Each removal is read from the world again on a run after a stop, so what went already is not
removed twice; a deletion that did not happen (the branch or the forge's copy moved since) keeps
the cleanup due (`main:land.drop_forge_copy`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import (
    changes,
    clean_done,
    clean_items,
    item_leaves,
    merge_step,
    merge_world,
)
from lem.app.tasks import probes_gone
from lem.kernel.errors import Refusal
from lem.model.landing import clean
from lem.model.landing.clean_items import Outcome, given
from lem.records.journal.task import StateNoted
from lem.records.landing.merge import Cleaned, Cleaner
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.kernel.envelope import Envelope
    from lem.records.record import Record


def failed(what: str, branch: str, slug: str) -> Refusal:
    """The refusal of a deletion git or the forge did not make: the cleanup stays due."""
    return Refusal(
        "not-deleted",
        f"{what} of {branch} was not deleted: it is no longer at the commit the task left",
        f"lem land clean {slug} runs again; what went already is not removed twice",
    )


def swept(context: Context, sweep: clean.Sweep, by: Cleaner) -> Cleaned:
    """Remove what `sweep` names, and say what went and what stayed, and who took it."""
    git, world = context.ports.git, context.world
    checkout, slug = context.workspace.checkout, context.record.task.slug
    if sweep.worktree:
        git.worktree_remove(checkout, context.worktree)
    if sweep.branch and not git.branch_delete(
        checkout, world.branch, world.local or ""
    ):
        raise failed("the local branch", world.branch, slug)
    ref = f"refs/heads/{world.branch}"
    if sweep.remote is not None and not context.ports.forge.delete_ref(
        ref, sweep.remote
    ):
        raise failed("the forge's copy", world.branch, slug)
    return Cleaned(
        worktree_gone=True,
        branch_gone=sweep.branch or world.local is None,
        forge_branch_gone=sweep.remote is not None or world.remote is None,
        branch_left=sweep.branch_left,
        rebased=sweep.rebased is not None,
        at=world.now,
        by=by,
    )


def ended(record: Record, *, cleaned: Cleaned, line: str | None = None) -> Record:
    """The record with what the cleanup did, and the landing ended; a refusal the server's
    cleanup kept before is answered. A `line` on the task's backlog item is a state line of
    its journal, in the task's status, at the cleanup's moment."""
    done = changes.landing(record, cleaned=cleaned, phase="ended", unclean=None)
    if line is None:
        return done
    entry = StateNoted(at=cleaned.at, status=record.task.status, line=line)
    return changes.noted(done, entry)


def facts_of(context: Context) -> clean.Facts:
    """What git says of the task's branch, the rebase's proof only where it decides, and of
    its worktree while it is there: whether its HEAD is the branch, and a cherry-pick."""
    landing = context.record.landing or Landing()
    merged = landing.merged
    asks = merged is not None and clean.asks_rebase(
        context.world, merged, landing.pushed
    )
    found = merge_world.branch_facts(context, merged, asks=asks)
    return place_facts(context, found)


def place_facts(context: Context, found: clean.Facts) -> clean.Facts:
    """The facts `found` with the worktree's: while it is there, whether its HEAD is the
    task's branch and whether a cherry-pick runs there; when its folder is not where Lem made
    it, the worktree git still registers for the task."""
    world, git, path = context.world, context.ports.git, context.worktree
    if world.tip is not None:
        on_branch = git.branch_of(path) == world.branch
        return found.at(
            on_branch=on_branch, picking=bool(git.tip(path, "CHERRY_PICK_HEAD"))
        )
    if not world.branch:
        return found
    entry = git.registered(context.workspace.checkout, path, world.branch)
    return found if entry is None else found.away(entry.path, missing=entry.missing)


def act(context: Context, by: Cleaner = "session") -> Outcome:
    """Name the backlog items an ended task's branch adds that never landed, while the branch
    is there; remove the task's probes, then what may go, the backlog item of a landed task
    too, and end the landing."""
    sweep = clean.decide(context.record, context.world, facts_of(context))
    if isinstance(sweep, Refusal):
        raise sweep
    checkout = context.workspace.checkout
    lost = clean_items.read(
        context.ports.git, checkout, context.record, context.world, sweep
    )
    probes_gone.cleared(context.workspace, context.record.task.slug)
    cleaned = swept(context, sweep, by)
    line = item_leaves.step(context)
    context.write(context.record, partial(ended, cleaned=cleaned, line=line))
    return given(cleaned, lost, line)


def run(folder: Path, slug: str) -> Envelope:
    """`lem land clean SLUG`, with the line that names the items that never landed; the
    stored result when the cleanup ran already."""
    done = clean_done.stored(folder, slug)
    if done is not None:
        return done
    return clean_items.told(merge_step.landed(folder, slug, "clean", act))
