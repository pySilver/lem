"""`lem task again SLUG`: the owner's start again of a task, in his name. A start again ends the
task as a drop does and opens a new one, `SLUG-2`, with the same ask, from the base, with
`learned.md`. Check his proof and the refusals before stopping checks. Check again under the
step lock and reserve the branch before writing `again.json`. Write `learned.md` while the old
plan is there. Tag the tip locally, close its pull request and pass the queued tasks and
cleanup to `again_new.py`.

Refuse his reply on a question that a newer ask replaced before the intent is read, so it holds
with an intent on record too (`again_order.py`). Read an unfinished intent before refusing an
ended task so a retry can finish with the same word. A finished intent leaves the old task
ended. `lem task again SLUG --ask` puts the start again to him first (`again_ask.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.tasks import (
    again_file,
    again_intent,
    again_new,
    again_pull,
    drop,
    learned,
    ports,
    release,
)
from lem.app.tasks.again_order import replaced
from lem.app.tasks.where import WORKTREES
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.task import again_task
from lem.records.again import Intent
from lem.records.base import Frozen
from lem.store import places, steps, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.tasks.again_word import Proof
    from lem.app.wiring import Ports
    from lem.ports.plannotator_messages import Put
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

# The start again's name on the task's step lock, which names its command.
STEP = "task again SLUG"
HEADS = "refs/heads/"
TAGS = "refs/tags/"


class Started(Frozen, frozen=True, kw_only=True):
    """What a start again did: the new task and its branch, the old task, the tag that keeps
    the old branch's tip (None with no branch), the pull request it closed, each line of what
    stayed, and the line the owner reads."""

    task: str
    origin: str
    branch: str
    tag: str | None = None
    pull: str | None = None
    left: tuple[str, ...] = ()
    says: str


def learned_once(where: places.Workspace, record: Record, intent: Intent) -> None:
    """Step 4: `learned.md` from the old task's files, its plan in its worktree, and the owner's
    word; once, so that a run again after the worktree went never writes it without the plan."""
    slug = record.task.slug
    if again_file.read(where, slug).learned:
        return
    path = where.lem / WORKTREES / slug
    learned.written(where, record, path if path.is_dir() else None, intent.word)
    again_file.learned(where, slug)


def tagged(given: Ports, where: places.Workspace, record: Record) -> str | None:
    """Step 5: the tag on the old branch's tip; None for a task with no branch."""
    branch, checkout = record.task.branch, where.checkout
    if branch is None:
        return None
    name = again_task.tag_of(record.task.slug)
    tip = given.git.tip(checkout, HEADS + branch)
    if tip is None:
        return name if given.git.tip(checkout, TAGS + name) else None
    refused = given.git.tag(checkout, name, tip)
    if refused is not None:
        raise Refusal(
            "again-tag",
            f"git did not make the tag {name} at {tip}: {refused.said}",
            f"the owner reads git log {name}, then the start again runs again",
        )
    return name


def says_of(old: str, done: Started, said: str | None) -> str:
    """The line the owner reads: where the work goes on, the tag, the pull request, and what
    stayed."""
    kept = (
        f"its commits stay under the tag {done.tag} on this Mac"
        if done.tag
        else "it had no branch, so no tag keeps one"
    )
    closed = f", and pull request {done.pull} is closed" if done.pull else ""
    lines = " ".join((*done.left, said or ""))
    went = f"{old} goes on as {done.task}, on {done.branch} from the base with what it learned"
    return f"{went}; {kept}{closed}. {lines}".strip()


def kept(
    given: Ports, where: places.Workspace, record: Record, intent: Intent
) -> tuple[str | None, again_pull.Closed]:
    """Steps 4 to 6: `learned.md`, the tag, and the close of the old pull request."""
    learned_once(where, record, intent)
    tag = tagged(given, where, record)
    comment = again_task.comment(record.task.slug, (intent.new, intent.branch), tag)
    return tag, again_pull.closed(given, record, comment)


def opened(
    given: Ports, where: places.Workspace, record: Record, intent: Intent
) -> str | None:
    """Steps 7 to 10: the queued tasks, the drop and the publish, the new task's files and
    worktree, and the removal; the line of an old branch that stays."""
    slug = record.task.slug
    again_new.queued(where.state, record, intent.new)
    again_new.reserved(given, where.checkout, intent)
    line = again_task.LINE.format(intent.new)
    again_new.dropped(where, slug, line, clock.now())
    again_new.placed(given, where, slug, again_new.published(where, record, intent))
    return again_new.removed(given, where, record)


def finished(
    given: Ports, where: places.Workspace, slug: str, intent: Intent
) -> Started:
    """Steps 4 to 10, each that is not done."""
    record = tasks.read(where.state, slug)
    tag, pull = kept(given, where, record, intent)
    stays = opened(given, where, record, intent)
    again_file.ended(where, slug)
    done = Started(
        task=intent.new,
        origin=slug,
        branch=intent.branch,
        tag=tag,
        pull=pull.url,
        left=tuple(line for line in (pull.left, stays) if line),
        says="",
    )
    return replace(done, says=says_of(slug, done, intent.said))


def locked(where: places.Workspace, slug: str, held: Intent | OwnerWord) -> Started:
    """Steps 2 to 10 under the step lock: the intent his word gives, or the one on record."""
    given = ports.bound(where)
    intent = (
        held
        if isinstance(held, Intent)
        else again_intent.intended(given, where, slug, held)
    )
    return finished(given, where, slug, intent)


def started(folder: Path, slug: str, given: tuple[Proof, Put | None]) -> Started:
    """Start the task `slug` again with the proof of the owner's word `given` (the call's
    proof, and Lem's question of the breaker that waits), or finish the start again its intent
    holds."""
    where = places.workspace(folder)
    record = release.checked(where.state, slug)
    replaced(folder, slug, given[0][1])
    intent = again_file.pending(where, slug)
    held = intent or again_intent.proven(folder, where, record, given)
    drop.stop_checks(where, slug)
    now = clock.now()
    with steps.waited(where.state, slug, STEP, now):
        return locked(where, slug, held)
