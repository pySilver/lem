"""One landing step: under the task's step lock, the record and the world read fresh, the step
refused unless it is the due one, its effects, and the due step after it (`landing.md` C and G).

A step's act writes its evidence through `store.tasks.update` with the revision it read, or,
in the checks' step and at the end of the polish pass (`checks_ready.written`,
`checks_criteria.red`), through `store.tasks.applied` over the record as it is now, which keeps
a span the session marks while the checks run; never across an effect. A task that does not
exist is refused before any lock or look.
"""

from contextlib import contextmanager
from dataclasses import replace
from typing import TYPE_CHECKING

from lem.app.landing import cleanup_world, frame, say, step_release, step_reply
from lem.app.landing.world import gather
from lem.kernel import clock
from lem.model.landing import phases, world
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.records.base import Moment

type Act = Callable[[frame.Context], object]
type Check = Callable[[frame.Context], None]


def opened(
    workspace: places.Workspace,
    slug: str,
    now: Moment,
    *,
    verb: world.Verb | None = None,
) -> frame.Context:
    """The context of a step: the ports, the record and the world after a fetch; for the
    cleanup of a task that ended, the world from git alone, with no fetch and no forge."""
    record = step_release.at_step(workspace.state, slug, verb)
    ports = frame.bound(workspace)
    found = (
        cleanup_world.cleanup(ports, workspace, record, now)
        if verb == "clean"
        else None
    )
    found = found or gather(ports, workspace, record, now, fetch=True)
    return frame.Context(ports=ports, workspace=workspace, record=record, world=found)


def allowed(context: frame.Context, verb: world.Verb) -> frame.Context:
    """The context, when `verb` is the due step; else its refusal."""
    due = phases.due(context.record, context.world)
    if due.step != verb:
        raise say.not_due(context.record.task.slug, verb, due)
    return context


def looked(context: frame.Context) -> world.Due:
    """The due step after the act, from the record and the world as they are now."""
    return step_reply.looked(context)


@contextmanager
def held(
    folder: Path, slug: str, verb: world.Verb, check: Check | None = None
) -> Iterator[frame.Context]:
    """The context of the step `verb` of the task `slug`, under its step lock, refused unless
    it is the due one; `check` refuses it there too, from the record and the world of that
    moment, when the caller may not take it (`fixed_run.py`)."""
    workspace = places.workspace(folder)
    tasks.read(workspace.state, slug)
    now = clock.now()
    with steps.step(workspace.state, slug, verb, now) as holder:
        context = allowed(opened(workspace, slug, now, verb=verb), verb)
        if check is not None:
            check(context)
        yield replace(context, run=holder.run)


def landed(folder: Path, slug: str, verb: world.Verb, act: Act) -> Envelope:
    """Run the step `verb` of the task `slug` with its act, and give its envelope."""
    with held(folder, slug, verb) as context:
        return step_reply.finished(context, verb, act(context))
