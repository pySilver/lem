"""One row of Waits for you, for one thing the owner does (`board_pages.wait_article` and
`board_model.wait_say` on `main`): its verb and where it goes, its time, its task and state, its
facts, and where he answers.

On a page of this Mac a click on the verb goes to the task's session, opened first when none
carries it; through the tailnet door only the row of a session the task lacks opens one, at the
Mac. A row links the task's thread in the Inbox only when the server's record holds a message of
that row, or the Inbox received an ask of the task whose questions wait there (`ways.inbox_link`):
a talk's wait, whose question has its one place in the task's session, makes no message
(`addons/inbox/source.py`, `shaped`), so its row links no thread until a move carries its
questions to the Inbox while the owner is away from the Mac (`model/asks/moved.py`).
"""

from typing import TYPE_CHECKING

from lem.board.inputs import clock, names
from lem.board.inputs.waits import Wait
from lem.board.views import standing, where, words
from lem.board.views.panel import go, ways
from lem.board.views.waits import facts, kinds
from lem.model.owner import verbs
from lem.model.owner.looks import Row, waited
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.board.inputs.text import View
    from lem.board.inputs.ways import Go
    from lem.board.views.world import Seen, World

UNDER: View = "waits"
# The rows whose click opens a session through the tailnet door.
SESSIONS = frozenset(("session", "stopped"))


def wait(world: World, seen: Seen, row: Row, rows: tuple[Row, ...]) -> Wait:
    """The row of `row`, one of the task's `rows`."""
    task = seen.record.task
    said = kinds.said(seen, row)
    verb = verb_of(seen, row)
    told = facts.facts(world, seen, row, verb)
    return Wait(
        id=f"wait-{kinds.key_of(seen, row)}",
        kind=row.kind,
        look=said.look,
        icon=said.icon,
        verb=verb,
        href=href_of(world, seen, UNDER),
        go=go_of(world, seen, row),
        since=clock.since(waited(row), world.clock.now, said.note),
        task=names.title_of(task.slug),
        state=standing.standing(seen, rows).label,
        what=told.what,
        sub=told.sub,
        marks=told.marks,
        reasons=told.reasons,
        where=where.where(seen, row),
        inbox=ways.inbox_link(world, seen.record.task.slug, (row,)),
    )


def verb_of(seen: Seen, row: Row) -> str:
    """What the owner does, in the board's words: his step says the stage's line."""
    task = seen.record.task
    hold = task.hold
    if row.kind == "held" and isinstance(hold, OwnerHold) and row.say is None:
        return words.capital(words.said(hold.line))
    return verbs.verb(row, task, seen.record.landing)


def href_of(world: World, seen: Seen, under: View) -> str:
    """Where the verb goes: the task's panel."""
    return names.task_href(world.viewer.base, seen.record.task.slug, under=under)


def go_of(world: World, seen: Seen, row: Row) -> Go | None:
    """The click of the row that goes to the task's session (`go.go_of`): any row's at the
    Mac, and through the tailnet door only a row of a session the task lacks."""
    if not world.viewer.local and row.kind not in SESSIONS:
        return None
    return go.go_of(world, seen)
