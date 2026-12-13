"""The tab Timeline of a task, `/HOST/WORKSPACE/tasks/SLUG/timeline` (`board_task.timeline_tab`
and `feed_card` on `main`): the overview of the task's time (`overview.py`), the card of the
task's time, and under it the events that explain the chart, the newest first, with every other
event in one closed fold and its count (criterion 6 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`). The newest move's words are the
large card's on the Overview, so its row names only the state.

The split runs on the whole list the feed's sources give (`activity/happenings.py`), before any
cut, and the fold holds every other row: the rows that explain the chart are never cut. Timeline
makes its own rows from the feed's output, which the Activity keeps as it is: a command's row says
the command, its result and its run's start, with its last line in a closed fold; a new round of
the landing says why the checks run again; a refused run's end gives its reason.

A task whose journal retention folded into one summary has neither: its tab says that they went
with its events, and links to its Artifacts.
"""

from typing import TYPE_CHECKING, NamedTuple

from msgspec.structs import asdict, replace

from lem.board.inputs.clock import fixed
from lem.board.inputs.names import plural
from lem.board.inputs.task.glance import Fold
from lem.board.inputs.task.timeline import Event, Timeline
from lem.board.views import owed, standing
from lem.board.views.activity import feed, happenings
from lem.board.views.checks.commands import word_of
from lem.board.views.glance import last_line
from lem.board.views.panel import pruned
from lem.board.views.timeline import card, explains, frame, overview

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import datetime

    from lem.board.views.world import Seen, World
    from lem.model.landing.checks_result import Ran

# The fold of every event that does not explain the chart.
FOLD = "tl-more"
FOLD_SAID = "Every other event"
# The hover of a command's time, the start of its run, or its end where no start is on record.
STARTED = "The start of the run"
ENDED = "The end of the run: no record of its start"


class Rows(NamedTuple):
    """The task's rows that explain the chart, and every other row, each the newest first."""

    shown: tuple[Event, ...]
    more: tuple[Event, ...]


class Source(NamedTuple):
    """The feed's whole list of the task's rows, oldest first, the mark of each row of its
    journal, and the place of its newest move (-1 with none)."""

    told: tuple[happenings.Happening, ...]
    marks: explains.Marks
    newest: int


def timeline(world: World, slug: str) -> Timeline:
    """The tab of the task `slug`."""
    seen = owed.seen(world, slug)
    record = seen.record
    if pruned.summary_of(seen) is not None:
        return Timeline(went=pruned.went(world, seen, "timeline"))
    stands = standing.standing(seen, owed.of_task(world, slug))
    drawn = frame.frame_of(record, world.clock.now)
    rows = split(world, seen)
    return Timeline(
        glance=overview.glance(record, stands, drawn, world.clock),
        time=card.time_card(record, stands.look, drawn, world.clock),
        events=count_line(rows),
        feed=rows.shown,
        fold=fold_of(len(rows.more)),
        more=rows.more,
    )


def split(world: World, seen: Seen) -> Rows:
    """The task's rows, split on the feed's whole list before any cut."""
    rows = tuple(reversed(tuple(placed(world, seen))))
    shown = chosen(rows, shown=True)
    return Rows(shown=shown, more=chosen(rows, shown=False))


def chosen(
    rows: tuple[tuple[explains.Mark, Event], ...], *, shown: bool
) -> tuple[Event, ...]:
    """The rows that explain the chart, or the others."""
    return tuple(event for mark, event in rows if mark.shown == shown)


def placed(world: World, seen: Seen) -> Iterator[tuple[explains.Mark, Event]]:
    """Each row of the task with its mark, oldest first."""
    source = source_of(seen)
    for place, row in enumerate(source.told):
        mark = mark_of(source.marks, row)
        event = row_at(world, place, row, source.newest)
        yield mark, made(world, mark, event)


def source_of(seen: Seen) -> Source:
    """The feed's rows of the task and the marks of its journal's."""
    told = happenings.of(seen)
    marks = explains.marks_of(seen.record)
    return Source(told=told, marks=marks, newest=newest_state(told))


def mark_of(marks: explains.Marks, row: happenings.Happening) -> explains.Mark:
    """The mark of a row: an entry's by its moment and words, in the journal's order; a
    question to the owner is a hold and its end, and explains the chart; Lem's acts on the
    sessions and the seats' errors do not."""
    if row.source == happenings.ASKED:
        return explains.Mark(shown=True)
    if row.source != happenings.ENTRY:
        return explains.Mark()
    found = marks.get((row.at, row.told))
    return found.popleft() if found else explains.Mark()


def newest_state(told: tuple[happenings.Happening, ...]) -> int:
    """The place of the task's newest move, or -1 with none."""
    states = [place for place, row in enumerate(told) if row.state]
    return states[-1] if states else -1


def row_at(world: World, place: int, row: happenings.Happening, newest: int) -> Event:
    """A row of the task's feed; the newest move names only its state."""
    if place == newest:
        bare = row.told._replace(text="", sub="")
        row = row._replace(told=bare)
    happened = feed.row(world, None, f"tev-{place}", row)
    return Event(**asdict(happened))


def made(world: World, mark: explains.Mark, event: Event) -> Event:
    """A row with what Timeline adds to the feed's words: a command's result, its run's start
    and its last line; a new round's cause; a refused run's reason."""
    if mark.ran is not None:
        return command(world, mark.ran, mark.start, event)
    if mark.cause:
        return replace(event, text=mark.cause, sub=event.text)
    if mark.reason and mark.reason not in (event.text or ""):
        said = (event.sub, f"Reason: {mark.reason}")
        return replace(event, sub=" · ".join(filter(None, said)))
    return event


def command(world: World, ran: Ran, start: datetime | None, event: Event) -> Event:
    """A command of a run: the command, its result and its run's start, and its last line in
    a closed fold, whole."""
    clock = world.clock
    if start is None:
        at = fixed(event.at.at, clock.now, clock.zone, ENDED)
    else:
        at = fixed(start, clock.now, clock.zone, STARTED)
    return replace(
        event,
        head="",
        text=ran.command,
        mono=True,
        sub=None,
        word=word_of(ran),
        last=last_line(ran.last),
        at=replace(at, shown=f"at {at.shown}"),
    )


def count_line(rows: Rows) -> str:
    """`5 of 128 events`: how many explain the chart, of all the task's events."""
    count = len(rows.shown) + len(rows.more)
    return f"{len(rows.shown)} of {plural(count, 'event')}"


def fold_of(count: int) -> Fold | None:
    """The fold of every other event, with their count; none when every event is in view."""
    if not count:
        return None
    return Fold(id=FOLD, said=FOLD_SAID, count=count)


def tab(world: World, seen: Seen) -> Timeline:
    """The tab Timeline of the task of `seen`, as the panel takes a tab."""
    return timeline(world, seen.record.task.slug)
