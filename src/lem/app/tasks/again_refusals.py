"""The refusals of a start again, read before anything is written or stopped
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, "How it works", step 1; criteria 2,
3 and 4, decisions 4, 10 and 12).

- The task ended: a new request starts the work again (`/lem new`).
- A feature whose parts have not ended, each named: a drop of a feature ends each part, which his
  word to start the feature again did not ask for.
- Its branch is the base or protected (`invariants.protected`, as `clean.decide` checks it first).
- Its worktree holds changes or files git does not track, each named: the removal would lose them.
- Its worktree is in use, or git registers it elsewhere, with the cleanup's own lines
  (`model/landing/clean.py`, `Facts.held`).
- A probe of the task stands.
- A tag of the start again's name holds another commit than the branch's tip.

A task with no branch yet has nothing of git to keep or remove, and meets none of the last five.
"""

from typing import TYPE_CHECKING

from lem.app.landing import clean, cleanup_world, frame
from lem.app.tasks import drop_feature, probes_gone, where
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing.clean import Facts
from lem.model.landing.invariants import protected
from lem.model.task import again_task, claim

if TYPE_CHECKING:
    from lem.app.wiring import Ports
    from lem.records.record import Record
    from lem.store.places import Workspace

HEADS = "refs/heads/"
TAGS = "refs/tags/"
LISTED = ", "


def ended(record: Record) -> None:
    """Refuse the start again of a task that ended: merged, answered or dropped."""
    task = record.task
    if task.status not in claim.ENDED:
        return
    raise Refusal(
        "again-ended",
        f"{task.slug} is {task.status}: a task that ended is not started again, and nothing "
        "of it changed",
        f"new work for it is a new request: /lem new {task.ask}",
    )


def parts(workspace: Workspace, record: Record) -> None:
    """Refuse the start again of a feature whose parts have not ended, each named."""
    found = drop_feature.parts_named(workspace, record.task)
    running = [part.slug for part in found if part.status not in claim.ENDED]
    if not running:
        return
    slug = record.task.slug
    raise Refusal(
        "again-parts",
        f"{slug} is a feature whose parts have not ended ({LISTED.join(running)}): a start "
        "again of the feature would end each of them, which the owner's word did not ask for",
        f"the owner starts again or drops each part first, then the start again of {slug} "
        "runs again",
    )


def changes(ports: Ports, workspace: Workspace, record: Record) -> None:
    """Refuse the start again of a task whose worktree holds changes no commit holds, or files
    git does not track, each named."""
    path = workspace.lem / where.WORKTREES / record.task.slug
    if not path.is_dir():
        return
    named = ports.git.pending(path).paths()
    if not named:
        return
    slug = record.task.slug
    raise Refusal(
        "again-changes",
        f"the worktree of {slug} holds changes that no commit holds, or files git does not "
        f"track: {LISTED.join(named)}. Its removal would lose them, so nothing changed",
        f"the owner commits or removes {LISTED.join(named)}, then says start again once more",
    )


def guarded(workspace: Workspace, record: Record) -> None:
    """Refuse the start again of a task whose branch is the base or protected, as the cleanup
    checks it first."""
    rules = cleanup_world.ended_rules(workspace, record)
    guard = protected(record.task.branch or "", rules, "deletes")
    if guard is not None:
        raise guard


def held(ports: Ports, workspace: Workspace, record: Record) -> None:
    """Refuse the start again of a task whose worktree is in use or registered elsewhere, with
    the cleanup's own lines."""
    world = cleanup_world.ended_cleanup(ports, workspace, record, clock.now())
    context = frame.Context(
        ports=ports, workspace=workspace, record=record, world=world
    )
    refusal = clean.place_facts(context, Facts()).held(record.task.slug, world)
    if refusal is not None:
        raise refusal


def tagged(ports: Ports, workspace: Workspace, record: Record) -> None:
    """Refuse the start again when its tag holds another commit than the branch's tip."""
    branch = record.task.branch or ""
    tag = again_task.tag_of(record.task.slug)
    tip = ports.git.tip(workspace.checkout, HEADS + branch)
    found = ports.git.tip(workspace.checkout, TAGS + tag)
    if found is None or tip is None or found == tip:
        return
    raise Refusal(
        "again-tag",
        f"the tag {tag} holds {found}, not {tip}, the tip of {branch}: it keeps another "
        "commit, and Lem moves no tag",
        f"the owner reads git log {tag} and removes the tag, then the start again runs again",
    )


def probed(workspace: Workspace, slug: str) -> None:
    """Refuse the start again of a task whose probe stands."""
    found = probes_gone.standing(probes_gone.folder(workspace), slug)
    if not found:
        return
    names = LISTED.join(path.name for path in found)
    raise Refusal(
        "again-probe",
        f"the probe {names} of {slug} stands: its worktree comes from the task's branch",
        f"lem probe remove {slug}, then the start again runs again",
    )


def checked(ports: Ports, workspace: Workspace, record: Record) -> None:
    """Every refusal of a start again that the task, its git and its probes answer."""
    ended(record)
    parts(workspace, record)
    probed(workspace, record.task.slug)
    if record.task.branch is None:
        return
    guarded(workspace, record)
    changes(ports, workspace, record)
    held(ports, workspace, record)
    tagged(ports, workspace, record)
