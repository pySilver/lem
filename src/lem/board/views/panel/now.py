"""The large card of a task's Overview (`board_task.now_card` on `main`): what it does now and
who acts, its newest state's line, what its investigation found, where the owner answers, the
call to a breaker's document, the ways to the session and the Inbox, and the foot. A queued task
that waits for another task or its turn has for its head what the header's "Waits for" says, and
a task queued behind others shows no newest state's line, and in the first line of its read only
the tasks that still run before it (`waiting.opening_of`), since both stored lines can name a
task that ended."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.now import Now
from lem.board.views.panel import heads, lines, now_parts, shown, ways
from lem.board.views.panel.answer import answer, dropped_before
from lem.board.views.panel.waiting import opening_of, queued_behind, queued_words
from lem.board.views.where import ended, fixed_of, recovery
from lem.model.landing import review_owed
from lem.records.holds import BreakerHold, OwnerHold, Parked

if TYPE_CHECKING:
    from lem.board.inputs.ways import Way
    from lem.board.views.standing import Standing
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows

BREAKER = "Its document is the first card above: read it, then help, start again or drop the task."


def now(world: World, seen: Seen, rows: Rows, standing: Standing) -> Now:
    """The large card of the task of `seen`, with its rows of what waits for the owner."""
    task = seen.record.task
    breaker = isinstance(task.hold, BreakerHold)
    queued = queued_words(world, seen, rows)
    line = None if breaker else stored_line(seen)
    offered = () if breaker else ways_of(world, seen, rows, standing)
    return Now(
        look=standing.look,
        icon=standing.icon,
        live=standing.live,
        opening=opening_of(world, seen),
        who=now_parts.who_acts(standing, parked=isinstance(task.hold, Parked)),
        head=queued or heads.now_head(seen, dropped_before(rows)),
        shown=line,
        more=more_of(seen),
        found=now_parts.found(task.investigation),
        report=report_of(seen),
        where=where_of(seen, standing, line, rows, offered),
        breaker=BREAKER if breaker and not working(seen) else None,
        ways=offered,
        foot=now_parts.foot(world, seen, standing),
    )


def stored_line(seen: Seen) -> str | None:
    """The newest state's line; none for a task queued behind others, whose stored line can
    name a task that ended, also once the server gave it its turn."""
    if queued_behind(seen.record.task):
        return None
    return shown.shown(seen.record) or None


def more_of(seen: Seen) -> str | None:
    """Green or not green under the line of an open pull request; not green while its own
    commits owe the short read of changed output (`review_owed.shows_green`)."""
    landing = seen.record.landing
    proposed = landing.proposed if landing else None
    if seen.record.task.status != "open" or proposed is None:
        return None
    return "green" if review_owed.shows_green(seen.record) else "not green"


def report_of(seen: Seen) -> str | None:
    """The investigation's report, while the task's folder holds it."""
    if seen.record.task.investigation is None or now_parts.REPORT not in seen.files:
        return None
    return "The report is investigation.md in the task directory"


def where_of(
    seen: Seen,
    standing: Standing,
    line: str | None,
    rows: Rows,
    offered: tuple[Way, ...],
) -> str | None:
    """Where the owner answers, while the task is his and neither the line above nor, for
    rows whose place is the Inbox's thread (the question of what his repair should change, an
    answered task's choice), the Inbox's way with its link says it already; that way does not
    say that a choice's session ended, which these words then say."""
    task = seen.record.task
    if standing.column != "you" or isinstance(task.hold, BreakerHold):
        return None
    fixed = fixed_of(rows, seen.session)
    if fixed is not None and linked(offered) and not ended(rows, seen.session):
        return None
    said = recovery(seen.record) or fixed or answer(task, dropped_before(rows))
    return None if said == line else said


def linked(offered: tuple[Way, ...]) -> bool:
    """Whether a way of `offered` is the Inbox's, with its link to the task's thread."""
    inbox = (way for way in offered if way.kind == ways.INBOX)
    return any(way.link is not None for way in inbox)


def working(seen: Seen) -> bool:
    """Whether the task's session works on the owner's answer now."""
    session = seen.session
    return session is not None and session.live and session.working


def ways_of(
    world: World, seen: Seen, rows: Rows, standing: Standing
) -> tuple[Way, ...]:
    """The Inbox's way when the task's thing went there, else the session's for his wait; the
    two lines a parked task's owner types."""
    task = seen.record.task
    found = ways.inbox_ways(world, seen, rows)
    if not found and standing.column == "you" and isinstance(task.hold, OwnerHold):
        found = ways.session_ways(world, seen)
    typed = lines.owner_lines(task) if isinstance(task.hold, Parked) else ()
    return (*found, *typed)
