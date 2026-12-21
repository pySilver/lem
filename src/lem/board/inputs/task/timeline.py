"""The tab Timeline of a task, `/HOST/WORKSPACE/tasks/SLUG/timeline`: who held the work, drawn as
lanes over the task's time, its stretches (the build's tasks, the checks, the pull request) as
bands, and the task's events: an overview over the chart (its verdict and its steps), the events
that explain the chart under it, and every other event in one closed fold with its count.

A view gives each place as a percent of the chart's width, and each tip the moments it spans
with their clock times in the board's zone, at each moment's own date: the browser's tip prints
those times as they are and counts the length from the moments.
"""

from lem.board.inputs.activity import Happened, Tick
from lem.board.inputs.parts import Input
from lem.board.inputs.task.glance import Fold, Glance, LastLine
from lem.board.inputs.task.overview import Went
from lem.board.inputs.text import Look, Plain
from lem.records.base import Moment


class Band(Input, frozen=True, kw_only=True):
    """A stretch of the task over every lane (`Task 2`, `Checks`): its id, where it starts and
    how wide it is, whether it is an odd one (its shade) or the one now, its short words (`T2`),
    the head and line of its tip, and the moments it spans (to now when it runs) with their
    clock times."""

    id: Plain
    left: float
    width: float
    odd: bool = False
    now: bool = False
    short: Plain
    head: Plain
    sub: Plain | None = None
    start: Moment
    end: Moment | None = None
    start_shown: Plain
    end_shown: Plain | None = None


class Spell(Input, frozen=True, kw_only=True):
    """A stretch a lane held the work: its id, where it starts and how wide it is, its band among
    the stretches it overlaps on the lane and their count of bands (each drawn in its share of
    the lane's height), whether it runs, the head and line of its tip, and the moments it spans
    with their clock times."""

    id: Plain
    left: float
    width: float
    band: int = 0
    bands: int = 1
    live: bool = False
    head: Plain
    sub: Plain | None = None
    start: Moment
    end: Moment | None = None
    start_shown: Plain
    end_shown: Plain | None = None


class Mark(Input, frozen=True, kw_only=True):
    """A moment on a lane (an answer, a move): its id, where it is, and its tip with the
    moment's clock time."""

    id: Plain
    left: float
    head: Plain
    sub: Plain | None = None
    at: Moment
    at_shown: Plain


class Track(Input, frozen=True, kw_only=True):
    """A lane (you, the lead, a builder, the checks, the review, the merge agent): its key and
    label, its color, its spells, the most bands one of them shares the lane with (the lane grows
    with it) and its marks; and on the legend, how long it held the work, its share and the
    legend's hover (none for a lane that held nothing)."""

    key: Plain
    label: Plain
    fill: Plain
    spells: tuple[Spell, ...] = ()
    bands: int = 1
    marks: tuple[Mark, ...] = ()
    held: Plain | None = None
    held_title: Plain | None = None


class Time(Input, frozen=True, kw_only=True):
    """The card Where the time went: its look, the task's whole time (`2h 42m in all`), what
    the shares add up to when two lanes held the same minutes, the bands, the lanes, the axis's
    day, ticks and length in hours (the lanes keep a width for each hour), and where the line of
    now is (none once the task ended)."""

    look: Look
    whole: Plain
    over: Plain | None = None
    bands: tuple[Band, ...] = ()
    tracks: tuple[Track, ...] = ()
    day: Plain
    ticks: tuple[Tick, ...] = ()
    hours: float
    now: float | None = None


class Event(Happened, frozen=True, kw_only=True):
    """An event of the task's own feed: a row of the feed, and for a command of the checks its
    result (`passed`, `exit 1`) and its last line in a closed fold."""

    word: Plain | None = None
    last: LastLine | None = None


class Timeline(Input, frozen=True, kw_only=True):
    """The tab: its overview, the card of the time, the card of the events (its line, the rows
    that explain the chart, and the fold of every other row with those rows), and what went
    with a pruned task's events."""

    glance: Glance | None = None
    time: Time | None = None
    events: Plain | None = None
    feed: tuple[Event, ...] = ()
    fold: Fold | None = None
    more: tuple[Event, ...] = ()
    went: Went | None = None
