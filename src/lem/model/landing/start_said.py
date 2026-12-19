"""What `start` refuses, each with its code, why and the fix that names the way on
(`land.start_locked` and `Task.need_worktree` on `main`)."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import owner_repair, repair_offer, waits_for
from lem.model.owner import inbox_line
from lem.records.holds import Blocked

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

# Why `start` blocks a task whose project names no command of the checks: the one block it
# sets itself, and clears once the commands are there.
NO_CHECKS = "the project has no command in its checks"
WORKTREES = ".lem/worktrees"


def unready(record: Record, world: World) -> Refusal | None:
    """Why the worktree may not land as it is: gone, or with changes nobody committed."""
    slug = record.task.slug
    if world.tip is None:
        return Refusal(
            "no-worktree",
            f"the task has no worktree at {WORKTREES}/{slug}",
            f"in the main checkout, `git worktree prune` forgets a worktree whose folder was "
            f"removed by hand, and `git worktree add {WORKTREES}/{slug} {world.branch}` "
            f"puts the task's branch back in it; then this step runs again. When the work "
            f"is gone with it, `lem task move {slug} dropped` ends the task",
        )
    # a rebase or a merge in progress leaves the worktree unclean: `base` names it, a builder's
    if not world.clean and not world.rebasing and not world.merging:
        return Refusal(
            "dirty",
            "the task's worktree has changes nobody committed",
            "the builder commits them or removes them, then this step runs again",
        )
    return None


def off_branch(record: Record, world: World) -> Refusal:
    """The refusal of a worktree whose HEAD is not the task's branch: a detached HEAD, or
    another branch."""
    slug = record.task.slug
    return Refusal(
        "off-branch",
        f"the task's worktree is not on its branch {world.branch}, which the landing "
        "pushes and deletes after the merge",
        f"`git -C {WORKTREES}/{slug} switch {world.branch}` in the main checkout puts it "
        "back on it, then this step runs again",
    )


def status(record: Record) -> Refusal:
    """The refusal of a task whose status starts no landing."""
    slug, now = record.task.slug, record.task.status
    return Refusal(
        "status",
        f"{slug} is {now}: only a ready task, or an open one whose base moved, starts a "
        "landing",
        f"lem task move {slug} ready, once its builder's change is committed",
    )


def not_open(record: Record) -> Refusal:
    """The refusal of `--conflicting` for a task that is not `open`. A task in `landing` whose
    round is started (as after the conflict stop of the server's run of the front) takes its
    next step from `lem land next`; any other task starts without the flag."""
    slug, now = record.task.slug, record.task.status
    started = record.landing.started if record.landing else None
    fix = f"lem land start {slug}, without --conflicting"
    if now == "landing" and started is not None:
        fix = (
            f"lem land next {slug} names the next step: round {started.round} is started "
            "already"
        )
    return Refusal(
        "status",
        f"--conflicting is for an open task whose pull request the forge calls "
        f"conflicting, and {slug} is {now}",
        fix,
    )


def held(record: Record) -> Refusal | None:
    """The refusal of a task that a hold keeps where it is, with the hold's `why` for a hold of
    a refusal that only the owner clears (`waits_for.held`); the block for want of checks,
    which `start` set, is no refusal: `start` takes the task back."""
    hold, slug = record.task.hold, record.task.slug
    if hold is None or (isinstance(hold, Blocked) and hold.why == NO_CHECKS):
        return None
    waits = waits_for.held(record.task)
    if waits is not None:
        return Refusal("held", f"{slug} {waits.why}; no landing starts", waits.fix)
    fix = hold.fix if isinstance(hold, Blocked) else f"lem task show {slug} names it"
    kind = hold.__struct_config__.tag
    return Refusal("held", f"{slug} is held ({kind}): no landing starts", fix)


def repairing(record: Record, world: World) -> Refusal | None:
    """The refusal of a new round of the proposed tip while the owner's repair of it runs and
    its builder committed nothing (`owner_repair.unmoved`): the round would rebase the tip and
    leave his repair out. None otherwise."""
    found = owner_repair.unmoved(record, world)
    if found is None:
        return None
    slug = record.task.slug
    fix = f"lem land next {slug} names the repair's step, and the step after its end"
    if found.what is None:
        why = f"the owner's repair of {found.tip} waits for his words of what to repair"
        return Refusal(
            "repair", f"{why}: a new round of that tip would leave it out", fix
        )
    why = (
        f"the owner's repair of {found.tip} runs ({repair_offer.shown(found)!r}), and its "
        "builder committed nothing"
    )
    return Refusal(
        "repair",
        f"{why}: a new round of that tip would leave the repair out",
        f'{fix}; when its builder commits nothing, lem land repair {slug} --none "REASON" '
        "ends it",
    )


def no_checks(record: Record) -> Refusal:
    """The refusal of a task whose project names no command of the checks: the task is
    blocked until they are there."""
    slug = record.task.slug
    why = (
        f"{NO_CHECKS}, so nothing would show that the change works; the task is blocked"
    )
    proposed = record.landing.proposed if record.landing else None
    ended = proposed.owner_merge if proposed else None
    if (
        ended
        and ended.state == "ended"
        and ended.why.startswith("the landing started over:")
    ):
        why = f"{why}. The owner's merge ended: {ended.why}; the owner merges it again"
    return Refusal(
        "no-checks",
        why,
        "add the commands to checks.commands in .lem/settings.toml, or, for the task "
        f"that sets up the checks, in its own branch's; then lem land start {slug} again",
    )


def waits(refusal: Refusal, slug: str, link: str | None) -> Refusal:
    """The refusal of the block for want of a command of the checks, with the one line the
    session says, as for every block of the owner's: what the task waits for, the key to set
    with one example, and the board's address `link` of the task's thread in his Inbox."""
    what = (
        f"{slug} waits for a check command: set checks.commands in .lem/settings.toml, "
        'for example commands = ["make test"]'
    )
    said = inbox_line.line(what, slug, link)
    return Refusal(refusal.code, refusal.why, refusal.fix, say=said)
