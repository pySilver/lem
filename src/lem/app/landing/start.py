"""`lem land start`: a round of the landing begins, and the task is `landing`. It has no effect
outside the record: a task whose project names no command of the checks is blocked, and an
open task whose pull request the forge calls conflicting starts its new round with
`--conflicting` unless a merge call needs reconciliation or a start is refused
(`model/landing/start.py:entry`, including the review's stop). A wake with `--conflicting`
after the forge stopped calling the pull request conflicting starts the round the due step names.
It is a conflict round only when GitHub's refusal of a merge for a conflict is kept
(`conflict_kept.asks_round`). The round's line follows its flag (`begin.line_of`).
`--conflicting` on a task that is not open is refused."""

from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import frame, review_archive, say, step
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.kernel.errors import Refusal
from lem.model.landing import begin, reconcile, start, start_said
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.landing.start import Started


def act(
    context: frame.Context, *, conflicting: bool, link: str | None = None
) -> Started:
    """Record the start of the round, or the block of a task with no command of the checks,
    whose refusal says the block's one line with the board's address `link` of the task's
    thread."""
    record, world = context.record, context.world
    on = context.ports.git.branch_of(context.worktree) if world.tip else None
    facts = start.Facts(on_branch=on == world.branch)
    started = start.decide(record, world, facts, conflicting=conflicting)
    if isinstance(started, Refusal):
        if started.code != "no-checks":
            raise started
        if not begin.is_blocked(record):
            context.write(
                record, partial(begin.blocked, refusal=started, now=world.now)
            )
        raise start_said.waits(started, record.task.slug, link)
    review_archive.before_start(record, context.folder)
    context.write(record, partial(begin.begun, started=started, world=world))
    return started


def called(context: frame.Context) -> bool:
    """Whether the forge calls the task's open pull request conflicting at the proposed head,
    with no merge call on record to reconcile first: a merge intent or an accepted call is
    settled before any new round (`reconcile.pending`)."""
    landing = context.record.landing
    if landing is None or landing.pull is None or landing.proposed is None:
        return False
    if landing.phase != "open" or reconcile.pending(landing, context.world) is not None:
        return False
    pull = context.ports.forge.pull(landing.pull.number)
    return pull.mergeable == "conflicting" and pull.head == landing.proposed.tip


def conflict_round(context: frame.Context, link: str | None) -> Started:
    """The round of a wake for a conflict: a conflict round while the forge calls the pull
    request conflicting (`called`); else the start is due as any step is, and its round is a
    conflict round only as `start.decide` makes it one, so that its flag and its line follow
    GitHub. A task that is not open keeps the flag, so that `start.decide` refuses it
    (`start_said.not_open`)."""
    if called(context):
        return act(context, conflicting=True, link=link)
    allowed = step.allowed(context, "start")
    opened = allowed.record.task.status == "open"
    return act(allowed, conflicting=not opened, link=link)


def woken(folder: Path, slug: str, link: str | None) -> Envelope:
    """`lem land start SLUG --conflicting`: the round of a wake for a conflict
    (`conflict_round`)."""
    workspace = places.workspace(folder)
    tasks.read(workspace.state, slug)
    now = clock.now()
    with steps.step(workspace.state, slug, "start", now):
        context = step.opened(workspace, slug, now)
        outcome = msgspec.Raw(msgspec.json.encode(conflict_round(context, link)))
        following = say.following(slug, step.looked(context))
    return Envelope(ok=True, outcome=outcome, following=following)


def run(
    folder: Path, slug: str, *, conflicting: bool, link: str | None = None
) -> Envelope:
    """`lem land start SLUG`, with the board's address `link` of the task's thread for the
    line of a block."""
    if conflicting:
        return woken(folder, slug, link)
    return step.landed(
        folder, slug, "start", partial(act, conflicting=False, link=link)
    )
