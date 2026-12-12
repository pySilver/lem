"""`lem land early SLUG`: the briefs of the early read of a fast task's change and of the draft of
its page, which the session runs on the line `lem: SLUG early` that the checks' step tells it
(`checks_early.py`), while that run of the checks holds the task's step lock.

It waits for nothing and takes no lock: it reads the lock's file, as `lem land checks --status`
does, and publishes both briefs only while the checks' step holds it with its run id
(`model/landing/early.py`). It writes no landing step, marks no span and uses up no attempt of the
review: the session marks each early agent's span as it starts it, and the review after a pass
takes the early read only of the run that passed. The world is read with no fetch, so the base it
names is the one the checks fetched at their start.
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
from lem.model.task.span_forms import EARLY_PAGE_JOB, EARLY_READ_JOB
from lem.records.base import Frozen
from lem.store import places, steps

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

# The prompts the two agents follow.
READ_PROMPT = "prompts/review.md"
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
    """The envelope of the published briefs, whose next starts both agents."""
    slug, answer = made.task, early.ANSWER.format(made.run)
    run = made.run[:SHORT]
    tip = made.tip[:SHORT]
    following = Next(
        act="spawn",
        job=f"{EARLY_READ_JOB}, {EARLY_PAGE_JOB}",
        paths=(made.read, made.page),
        why=(
            f"two agents start now, each marked as a builder of the landing: {EARLY_READ_JOB} "
            f"reads the change as {READ_PROMPT} says for an early read, with the brief "
            f"{made.read}, and writes {answer} in the task's folder; {EARLY_PAGE_JOB} drafts "
            f"the page as {PAGE_PROMPT} says, with the brief {made.page}, and writes `done` "
            "with the run id last; nothing waits for them, and the checks go on"
        ),
    )
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(made)),
        say=(
            f"the early read and the draft of the page of {slug} start with run {run} "
            f"of the checks, on {tip}"
        ),
        following=following,
    )
