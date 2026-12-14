"""A workspace for a duty of the board server: a checkout with Lem set up on fakes (as a task's
session has it, `unit.sessions.world`), its tasks, the forge's last look, a task's worktree, the
wakes of a task's session, and the duty at one moment with what the server keeps of the
workspace."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.owner import forge
from lem.app.sessions import acts, log
from lem.board.duties.context import Duty
from lem.board.duties.memory import Kept
from lem.records.landing.record import Landing, Pull
from lem.store import tasks
from unit.owner import looked as owner_facts
from unit.owner.looked import TIP

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.records.record import Record

PULL = Pull(number=44, url="https://github.com/o/r/pull/44", title="Gift note")


def duty_of(here: Here, now: datetime, kept: Kept | None = None) -> Duty:
    """The duty of the workspace `here` at `now`."""
    return Duty(name="shop", here=here, now=now, kept=kept or Kept())


def opened(here: Here, slug: str, **landing: object) -> Record:
    """An open task with pull request 44 and the landing's `landing` fields, on record."""
    landing.setdefault("pull", PULL)
    found = owner_facts.opened(slug, **landing).record
    return tasks.create(here.where.state, found)


def landing_of(found: Record) -> Landing:
    """The landing of a task on record, which an open task has."""
    assert found.landing is not None
    return found.landing


def looked(here: Here, slug: str, mergeable: str, head: str = TIP) -> None:
    """The forge's last look: the task's pull request at `head`, as GitHub calls it."""
    seen = {slug: forge.Seen(head=head, mergeable=mergeable)}
    look = forge.Look(seen=seen)
    (here.where.state / forge.LOOK).write_bytes(msgspec.json.encode(look))


def worktree_of(here: Here, slug: str) -> None:
    """The task's worktree, as git leaves it."""
    folder = here.where.checkout / ".lem" / "worktrees" / slug
    folder.mkdir(parents=True)
    (folder / ".git").write_text("gitdir: elsewhere\n")


def woken(here: Here, slug: str) -> list[tuple[str, str | None]]:
    """Each open of the task's session on record with its why, then each wake with its why
    and head: a wake with no live session opens one."""
    found = log.read(here.folder(slug))
    opens: list[tuple[str, str | None]] = [
        (act.why, None) for act in found if isinstance(act, acts.Open)
    ]
    heads = [(act.why, act.head) for act in found if isinstance(act, acts.Wake)]
    return opens + heads
