"""`lem task open`: a task's record and its folder, under the workspace's claim lock.

The task opens `shaping`, or `queued` behind the tasks `--after` names, with the owner's words as
he gave them and his pictures (`--image`) in its `media/` folder (`pictures.py`). Each task
`--after` names is one of the records read under the workspace lock, so that no queue waits for a
task that never was or that the hourly prune moved out (`app/sessions/queued.py`). A ticket, a
backlog item and the dropped task it goes on from are claimed under the lock with the scan of
every record (`model/task/claim.py`); a part joins its feature's `after` there too, before its
own record is published (`feature.py`). An item of the backlog folder that git does not track
gets a copy of its bytes in the task's folder once the record is there, on the call that made the
record only (`item_at_open.py`). The same words again under the same slug are a retry and
pass, with no copy; other words, or another way to run, are another request under the same name
(`open_again.py`). `--auto` opens the task without the owner from its start, as a night's open
does. Both opens refuse `--plan-only` before anything is written (`opening.autonomous_of`). A
`busy.json` that Lem 0.4.26 left in Lem's home folder changes nothing: a task opens with the owner
unless its key says otherwise. Once the record is made, or found made by a retry, the lines of an
open that waited in the caller's pane, by `AGTERM_SESSION_ID` and `AGTERM_PANE_ID` of `environ`,
are removed (`app/sessions/open_line.opened`), and no other pane's; a refused open removes
nothing.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import open_line
from lem.app.tasks import (
    feature,
    item_at_open,
    open_again,
    pictures,
    pictures_saved,
    taken,
    where,
)
from lem.app.tasks.opening import Asked, autonomous_of, fresh
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.task import claim, part_of
from lem.records.base import Frozen
from lem.settings.load import settings_of
from lem.store import places, tasks, workspace

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.records.record import Record
    from lem.records.task import Task
    from lem.records.tickets import Tracker


class Opened(Frozen, frozen=True, kw_only=True):
    """The task opened: its slug, its folder and its status, and whether this call made it."""

    slug: str
    folder: str
    status: str
    made: bool = True
    said: str | None = None


def opened(
    folder: Path, asked: Asked, environ: Mapping[str, str] | None = None
) -> Opened:
    """Open the task `asked` names, from the folder of the call, with the owner's pictures in
    its `media/` folder: a file that is no picture, a `--branch` that is the base or a protected
    one, and a branch that is taken (`taken.py`) are refused before anything is written; a new
    task's pictures are in its folder before its record. The lines of an open that wait in the
    pane `environ` names are removed once the record is made; None names no pane."""
    asked = pictures.with_pictures(asked)
    made = recorded(folder, asked)
    if environ is not None:
        open_line.opened(places.workspace(folder).state, environ)
    note = None if made.made else pictures_saved.saved(made.folder, asked.pictures)
    if note is None:
        return made
    said = note if made.said is None else f"{made.said} {note}"
    return Opened(
        slug=made.slug,
        folder=made.folder,
        status=made.status,
        made=made.made,
        said=said,
    )


def recorded(folder: Path, asked: Asked) -> Opened:
    """The task's record, made or found again under the claim lock; a new one whose `--branch`
    is the base or a protected branch is refused before origin's fetch (`where.own_branch`)."""
    found = places.workspace(folder)
    state = places.state_of(found.checkout)
    settings = settings_of(found.checkout).settings
    kind = settings.tracker.kind if settings.tracker else None
    if asked.part_of is not None and asked.ticket is not None:
        raise part_of.ticketed(asked.slug)
    autonomous_of(asked)
    with workspace.held(state):
        retry = open_again.done(tasks.every(state), asked, kind)
        if retry is not None:
            return made_by(state, retry, made=False)
    if asked.branch is not None:
        where.own_branch(asked.branch, settings.branch)
    return published(found, asked, kind)


def published(found: places.Workspace, asked: Asked, kind: Tracker | None) -> Opened:
    """Fetch origin for the new task's branch, then claim and write its record."""
    seen = taken.seen(found, asked.slug, asked.branch)
    branch = feature.fetched(found, asked)
    with workspace.held(found.state):
        return created(found, asked, kind, (seen, branch))


def created(
    found: places.Workspace,
    asked: Asked,
    kind: Tracker | None,
    seen: tuple[taken.Seen, str | None],
) -> Opened:
    """Under the claim lock, return a prior start, or refuse a branch that is taken and an
    `--after` that names no other task, check the item, join a part's feature, and publish;
    then keep the bytes of an untracked item, read before the record, in the new task's folder
    (`item_at_open.py`); `seen` is what origin's fetch saw and the feature's branch on origin."""
    every = tasks.every(found.state)
    retry = open_again.existing(every, asked, kind)
    if retry is not None:
        feature.joined(found, retry, asked, seen[1])
        return made_by(found.state, retry, made=False)
    taken.refused(found, (asked.slug, asked.branch), every, seen[0])
    after_refused(asked, every)
    opening = fresh(found, asked, kind, clock.now())
    record = claim.claimed(opening, every, kind)
    pictures_saved.first(places.task_folder(found.state, asked.slug), asked.pictures)
    feature.joined(found, record.task, asked, seen[1])
    written = item_at_open.published(found, record)
    return made_by(found.state, written.task, said=seen[0].said)


def after_refused(asked: Asked, every: tuple[Record, ...]) -> None:
    """Refuse an `--after` that names the new task itself or no task of `every`, the records
    read under the workspace lock: a queue behind a task that is gone would wait for ever."""
    slugs = frozenset(record.task.slug for record in every)
    for one in asked.after:
        if one == asked.slug or one not in slugs:
            raise Refusal(
                "after",
                f"--after names the task {asked.slug} waits for, and {one} is no other "
                "task here",
                "lem task list names the tasks",
            )


def made_by(
    state: Path, task: Task, *, made: bool = True, said: str | None = None
) -> Opened:
    """What the open prints of the task's record."""
    slug = task.slug
    where = str(places.task_folder(state, slug))
    return Opened(slug=slug, folder=where, status=task.status, made=made, said=said)
