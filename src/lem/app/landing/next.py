"""`lem land next`: the due step of the landing, who takes it, and why, from the record and the
world now.

It takes no step lock and changes nothing but origin's refs, which it fetches. What the record
alone decides (a task not ready, one that ended, a landing after the forge's merge) is said with
no look at git or the forge; a landing that prepares or whose pull request is open reads the
world, since its due step depends on it. Who takes the step is the rule of
`model/landing/taker.py`: a parked task's step is nobody's, and its `next` waits for the owner's
resume; a step of the front's run on a moved base is the board's server's until a stop line of
its run, with the facts of that rule gathered beside the world (`front_proof.py`).

When the merge waits for the owner's word, the outcome holds beside the step the tip his typed
"merge" passes (`inbox_tip`): the tip of the merge question his Inbox holds now, which the command
line reads from the board's server's record, or the proposed tip when a refusal of it is kept,
since the server then sends the refusal as a note and asks no merge question of that tip
(`model/landing/typed_tip.py`). `model/landing/merge_asked.tip_why` refuses every other tip. While
the Inbox holds no question of the proposed tip and no refusal of it is kept (none yet, or the
older tip's until the server's next look sends the newer one), the command's `say` tells
him that the question of the proposed tip reaches the Inbox soon and that he may type "merge"
again then (`docs/plans/2026-12-05-one-question-one-place.md`, task 3).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    called_line,
    clean_taken,
    following,
    frame,
    front_proof,
    review_repair,
    step_release,
)
from lem.app.landing.world import gather
from lem.app.tasks import where
from lem.kernel import clock
from lem.kernel.envelope import Envelope, Next
from lem.model.landing import feature, phases, review_fix, taker, typed_tip
from lem.model.landing.world import Due
from lem.records.landing.record import Landing
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.ports.git import Git
    from lem.records.record import Record


class Asked(Due, frozen=True, kw_only=True):
    """The due step of the owner's merge, with the tip his typed "merge" passes: that of the
    merge question his Inbox holds now, or the proposed tip whose refusal is kept; none while
    neither is there."""

    inbox_tip: str | None = None


def due_with(workspace: places.Workspace, record: Record) -> tuple[Due, bool]:
    """The due step of the record's task with who takes it, and whether its merge squashes the
    branch; from the record when it alone decides, else gathered now."""
    found = phases.settled(record)
    if found is not None:
        facts = clean_taken.facts(workspace.state, record)
        return taker.taken(record, found, facts), True
    ports = frame.bound(workspace)
    world = gather(ports, workspace, record, clock.now(), fetch=True)
    facts = facts_of(ports.git, workspace, record, world)
    due = taker.taken(record, phases.due(record, world), facts)
    return due, feature.squashes(world)


def facts_of(
    git: Git, workspace: places.Workspace, record: Record, world: World
) -> taker.Facts:
    """What the rule of who takes the step reads beside the world: whether a part names the
    task, and the facts of the front's run, the proof of the same change among them, read in
    the task's worktree."""
    path = where.worktree(workspace, record.task.slug)
    front = front_proof.seen(git, path, record, world)
    return taker.Facts(feature=world.feature is not None, front=front)


def due_of(workspace: places.Workspace, record: Record) -> Due:
    """The due step of the record's task, from the record when it alone decides, else
    gathered now."""
    return due_with(workspace, record)[0]


def due_now(folder: Path, slug: str, inbox_tip: str | None = None) -> Envelope:
    """The due step of the task `slug`, with who takes it and the command that runs it; for
    the owner's merge, the tip `inbox_tip` of the merge question his Inbox holds now."""
    workspace = places.workspace(folder)
    record = step_release.observed(workspace.state, slug)
    due, squash = due_with(workspace, record)
    then = parked(record, due)
    if then is None and due.step == review_fix.STEP:
        then = review_repair.following(workspace.state, record)
    return asked_of(
        record, due, inbox_tip, then or following.following(slug, due, squash=squash)
    )


def asked_of(record: Record, due: Due, inbox_tip: str | None, then: Next) -> Envelope:
    """The due step as printed, with what comes next; beside the owner's merge, the tip his
    typed "merge" passes (`typed_tip.typed_tip`) and the line while that tip is not the
    proposed one."""
    if not called_line.on_his_word(due):
        encoded = msgspec.Raw(msgspec.json.encode(due))
        return Envelope(ok=True, outcome=encoded, following=then)
    typed = typed_tip.typed_tip(record, inbox_tip)
    shown = Asked(**msgspec.structs.asdict(due), inbox_tip=typed)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(shown)),
        say=unasked(record, typed),
        following=then,
    )


def unasked(record: Record, inbox_tip: str | None) -> str | None:
    """The line while his typed "merge" has no tip of the proposal to pass; None once the
    Inbox holds the merge question of the proposed tip or a refusal of it is kept."""
    proposed = (record.landing or Landing()).proposed
    tip = proposed.tip if proposed else None
    if tip is None or inbox_tip == tip:
        return None
    return (
        f"The owner's Inbox does not hold the merge question of {tip} yet: it reaches the "
        "Inbox soon, and the owner may type “merge” again then."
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
