"""`lem land next`: the due step of the landing, who takes it, and why, from the record and the
world now.

It takes no step lock and changes nothing but origin's refs, which it fetches. What the record
alone decides (a task not ready, one that ended, a landing after the forge's merge) is said with
no look at git or the forge; a landing that prepares or whose pull request is open reads the
world, since its due step depends on it. Who takes the step is the rule of
`model/landing/taker.py`: a parked task's step is nobody's, and its `next` waits for the owner's
resume.
"""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import clean_taken, following, frame, step_release
from lem.app.landing.world import gather
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.model.landing import feature, fixed, phases, taker
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import Due, World
    from lem.records.record import Record


def due_with(
    workspace: places.Workspace, record: Record, *, fetch: bool = True
) -> tuple[Due, bool]:
    """The due step of the record's task with who takes it, and whether its merge squashes the
    branch; from the record when it alone decides, else gathered now, after a fetch of origin
    with `fetch`."""
    found = phases.settled(record)
    if found is not None:
        facts = clean_taken.facts(workspace.state, record)
        return taker.taken(record, found, facts), True
    ports = frame.bound(workspace)
    world = gather(ports, workspace, record, clock.now(), fetch=fetch)
    return taken(record, world), feature.squashes(world)


def taken(record: Record, world: World) -> Due:
    """The due step in the world `world` with who takes it; a start, base or checks that needs
    the session says why after the step's own why (`fixed.judged`)."""
    due = phases.due(record, world)
    step = due.step
    judged = None
    if step in fixed.STEPS:
        judged = fixed.judged(record, world, step)
    facts = taker.Facts(
        feature=world.feature is not None,
        fixed=step in fixed.STEPS and judged is None,
    )
    found = taker.taken(record, due, facts)
    if judged is None or found.actor != taker.SESSION:
        return found
    return replace(found, why=f"{found.why}; the session takes it: {judged}")


def due_of(workspace: places.Workspace, record: Record) -> Due:
    """The due step of the record's task, from the record when it alone decides, else
    gathered now."""
    return due_with(workspace, record)[0]


def due_now(folder: Path, slug: str) -> Envelope:
    """The due step of the task `slug`, with who takes it and the command that runs it."""
    workspace = places.workspace(folder)
    record = step_release.observed(workspace.state, slug)
    due, squash = due_with(workspace, record)
    return said(record, due, squash=squash)


def said(record: Record, due: Due, *, squash: bool) -> Envelope:
    """What `lem land next` prints of the due step `due`; refused for a task under the release
    stop that owes no end."""
    step_release.reportable(record, due)
    encoded = msgspec.Raw(msgspec.json.encode(due))
    slug = record.task.slug
    return Envelope(
        ok=True,
        outcome=encoded,
        following=parked(record, due) or following.following(slug, due, squash=squash),
    )


def parked(record: Record, due: Due) -> Next | None:
    """The wait of a task the owner parked, while its step waits for his resume; else None."""
    if not taker.held(record) or due.step in taker.RESTS:
        return None
    slug = record.task.slug
    why = (
        f"the owner parked the task, and {due.step} waits for his resume: "
        f"lem task resume {slug} gives it back"
    )
    return Next(act="wait", why=why)


def yours(record: Record, due: Due, why: str) -> Envelope:
    """The server's due step `due` for the session to run itself, and why (`next_wait.py`):
    what `lem land next` prints, with `why` in `say` and the step's own command as `next`."""
    step_release.reportable(record, due)
    slug = record.task.slug
    command = f"lem land {due.step} {slug}"
    then = (
        f"{why}: run {command} yourself, the checks as a background command; its locks "
        "refuse a second run"
    )
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(due)),
        say=f"{slug}: {why}, so this session takes {due.step}",
        following=Next(act="run", command=command, why=then),
    )
