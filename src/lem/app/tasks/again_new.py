"""The steps of a start again after the close of the old pull request, each done once, so that a
run again after a cut does only what is not done
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`,
"How it works", steps 7 to 10; criteria 3, 6 and 7, decision 13).

7. Each queued task whose `after` names the old task names the new one in its place, under its own
   lock, before the drop, so that no reader sees the old task dropped with no successor. A feature
   whose part goes on keeps its `after` as it is: its part rejoins it (`feature.rejoined`).
8. The new branch, which step 3 reserved at the intent's start, is taken (one there at that
   commit already is the start again's own), the old task is dropped under the step lock the start
   again holds, with the line `started again as NEW` (on a record the server's close-drop dropped
   first, the line alone), and the new task is published with the owner's word as its first
   decision.
9. The old notes and `learned.md` go into the new task's folder, each only when it is not there,
   so a run again never writes over a file of the new interview; each breaker's document goes
   under the old task's slug (`OLD/breaker-N.md`), where the numbers of the new task's own
   breakers, counted from its own decisions, never reach it; and the new worktree is made on the
   reserved branch.
10. The old worktree goes, then the old branch, only at the tip its tag holds.
"""

from fnmatch import fnmatchcase
from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.tasks import (
    carry,
    drop,
    feature,
    goes_on,
    heads,
    resume_claim,
    where,
    worktree,
)
from lem.kernel import clock, release
from lem.kernel.errors import Refusal
from lem.model.task import again_task, claim, holds
from lem.model.task.resume_reads import BREAKERS
from lem.records.journal.task import StateNoted
from lem.records.record import Record
from lem.settings.load import settings_of
from lem.store import places, tasks, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports
    from lem.records.again import Intent
    from lem.records.base import Moment

HEADS = "refs/heads/"
TAGS = "refs/tags/"


def renamed(record: Record, *, old: str, new: str) -> Record:
    """The record with `new` in the place of `old` in its task's `after`, once."""
    named = (new if one == old else one for one in record.task.after)
    after = tuple(dict.fromkeys(named))
    return replace(record, task=replace(record.task, after=after))


def queued(state: Path, old: Record, new: str) -> None:
    """Step 7: each task that waits behind the old one waits behind the new one."""
    slug, feature_of = old.task.slug, old.task.part_of
    waiting = (
        record.task.slug
        for record in tasks.every(state)
        if slug in record.task.after
        and record.task.status not in claim.ENDED
        and record.task.slug != feature_of
    )
    for one in tuple(waiting):
        tasks.applied(state, one, partial(renamed, old=slug, new=new))


def reserved(ports: Ports, checkout: Path, intent: Intent) -> None:
    """Steps 3 and 8: the new branch at the intent's start; one there at that commit is the
    start again's own, and taken. A branch of that name that is somebody else's is refused with
    the fix of a start again, whose new task takes that name."""
    if ports.git.tip(checkout, HEADS + intent.branch) == intent.start:
        return
    try:
        heads.fresh(
            ports,
            checkout,
            (intent.branch, intent.start),
            origin_answered=intent.said is None,
        )
    except Refusal as refused:
        raise Refusal(
            refused.code,
            f"{refused.why}; the new task of the start again takes that name",
            f"the owner moves the branch {intent.branch} out of the way, here and on origin, "
            "then the start again runs again",
        ) from refused


def dropped(space: places.Workspace, slug: str, line: str, now: Moment) -> None:
    """Step 8: the old task dropped with `line`; a task the server dropped first gets the line
    alone, once."""
    record = tasks.read(space.state, slug)
    if record.task.status != drop.DROPPED:
        drop.locked(space, record, line, None, now)
        return
    notes = [one for one in record.journal if isinstance(one, StateNoted)]
    if notes and notes[-1].line == line:
        return
    change = partial(holds.moved, status=drop.DROPPED, line=line, now=now)
    tasks.update(space.state, slug, change, record.revision)


def claimed(space: places.Workspace, made: Record) -> Record:
    """Publish `made` under the workspace lock, with the claims of a resume."""
    tracker = settings_of(space.checkout).settings.tracker
    check = partial(
        resume_claim.checked,
        space,
        made,
        None,
        kind=tracker.kind if tracker else None,
    )
    return workspace.claimed(space.state, check)


def published(space: places.Workspace, old: Record, intent: Intent) -> Record:
    """Step 8: the new task on record with the owner's word, once."""
    state = space.state
    if (places.task_folder(state, intent.new) / tasks.RECORD).is_file():
        return tasks.read(state, intent.new)
    new = (intent.new, intent.branch)
    task = again_task.made(old.task, new, intent.word, clock.now())
    feature.rejoined(space, task)
    return claimed(space, Record(release=release.running(), task=task))


def absent(target: Path, name: str) -> bool:
    """Whether the folder `target` holds no file `name`."""
    return not (target / name).exists()


def kept_as(old: str, name: str) -> str:
    """The name the file `name` of the old task `old` takes in the new task's folder: a
    breaker's document goes under the old task's slug, since the new task numbers its own
    breakers from its own decisions (`app/decisions/breaker.py`, `made_of`) and its first one
    would else take the name of a carried one."""
    return f"{old}/{name}" if fnmatchcase(name, BREAKERS) else name


def renamed_files(old: str, files: dict[str, bytes]) -> dict[str, bytes]:
    """The files `files` of the old task `old`, each by the name it takes in the new task's
    folder (`kept_as`)."""
    return {kept_as(old, name): body for name, body in files.items()}


def carried(space: places.Workspace, old: str, new: Record) -> None:
    """Step 9: the old notes and `learned.md` that the new task's folder does not hold yet,
    each breaker's document under the old task's slug."""
    target = places.task_folder(space.state, new.task.slug)
    taken = carry.taken(places.task_folder(space.state, old))
    found = renamed_files(old, taken.files)
    files = {name: found[name] for name in found if absent(target, name)}
    goes_on.placed(space, new, carry.Taken(files=files, brief=None), "")


def placed(ports: Ports, space: places.Workspace, old: str, new: Record) -> None:
    """Step 9: the carried files, and the new worktree on the reserved branch."""
    carried(space, old, new)
    slug = new.task.slug
    if where.worktree(space, slug).exists():
        return
    asked = (new.task.branch, None)
    worktree.made(ports, space, tasks.read(space.state, slug), asked)


def unplaced(ports: Ports, space: places.Workspace, old: Record) -> None:
    """Step 10: the old worktree goes."""
    path = space.lem / where.WORKTREES / old.task.slug
    if path.is_dir():
        ports.git.worktree_remove(space.checkout, path)


def removed(ports: Ports, space: places.Workspace, old: Record) -> str | None:
    """Step 10: the old worktree, then the old branch at the tip its tag holds; the line of a
    branch that stays."""
    unplaced(ports, space, old)
    git, branch = ports.git, old.task.branch
    if branch is None:
        return None
    tip = git.tip(space.checkout, HEADS + branch)
    tag = again_task.tag_of(old.task.slug)
    if tip is None:
        return None
    kept = git.tip(space.checkout, TAGS + tag)
    if kept == tip and git.branch_delete(space.checkout, branch, tip):
        return None
    return f"the branch {branch} stays at {tip}: it is not at the tip its tag keeps"
