"""`lem land early SLUG`: the draft of
its page, which the session runs on the line `lem: SLUG early` that the checks' step tells it
(`checks_early.py`), while that run of the checks holds the task's step lock.

It waits for nothing and takes no lock: it reads the lock's file, as `lem land checks --status`
does, and publishes both briefs only while the checks' step holds it with its run id
(`model/landing/early.py`). It writes no landing step, marks no span and uses up no attempt of the
review. Keep both paths for sessions started before the draft PR change. A new session starts
only the page. The base is the one the checks fetched at their start.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import checks_last, early_brief, frame
from lem.app.landing.world import gather
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.kernel.errors import Refusal
from lem.model.landing import early, phases
from lem.model.task.span_forms import EARLY_PAGE_JOB
from lem.records.base import Frozen
from lem.store import places, steps

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

PAGE_PROMPT = "prompts/landing-explainer.md"
# The characters of a commit or a run id in a line.
SHORT = 9


class Published(Frozen, frozen=True, kw_only=True):
    """The early work of one run: the run, its tip and base, and the path of each brief in the
    task's folder."""

    task: str
    run: str
    tip: str
    base: str
    read: str
    page: str


def run(folder: Path, slug: str) -> Envelope:
    """`lem land early SLUG`: publish the two briefs of the run of the checks that holds the
    task's step lock now, or refuse."""
    context, held = opened(places.workspace(folder), slug)
    read, page = early_brief.published(context, held)
    return answered(
        Published(
            task=slug,
            run=held,
            tip=context.world.tip or "",
            base=context.world.base,
            read=read,
            page=page,
        )
    )


def opened(workspace: places.Workspace, slug: str) -> tuple[frame.Context, str]:
    """The context of the early work and the run id of the checks that hold the lock now;
    refused on the standard track, with no run of the checks, and past the checks. The world is
    read with no fetch."""
    record = release.checked(workspace.state, slug)
    held = run_of(workspace.state, record)
    ports = frame.bound(workspace)
    world = gather(ports, workspace, record, clock.now(), fetch=False)
    refused = early.due_at_checks(slug, phases.due(record, world))
    if refused is not None:
        raise refused
    return frame.Context(
        ports=ports, workspace=workspace, record=record, world=world, run=held
    ), held


def run_of(state: Path, record: Record) -> str:
    """The run id of the checks' step that holds the task's step lock now; refused on the
    standard track, and when no run holds it, with how their last run ended."""
    refused = early.track(record)
    if refused is not None:
        raise refused
    slug = record.task.slug
    holder = steps.holder_of(places.task_folder(state, slug) / steps.LOCK)
    ended = checks_last.ended_of(record)
    found = early.holding(
        slug,
        None if holder is None else holder.step,
        None if holder is None else holder.run,
        None if ended is None else ended.outcome,
    )
    if isinstance(found, Refusal):
        raise found
    return found


def answered(made: Published) -> Envelope:
    """Start only the page. Older sessions can still find the early read path."""
    run = made.run[:SHORT]
    tip = made.tip[:SHORT]
    following = Next(
        act="spawn",
        job=EARLY_PAGE_JOB,
        paths=(made.page,),
        why=(
            f"draft the page as {PAGE_PROMPT} says, with the brief {made.page}. "
            "Write the run id to done last. The checks go on."
        ),
    )
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(made)),
        say=f"the page of {made.task} starts with run {run} of the checks, on {tip}",
        following=following,
    )
