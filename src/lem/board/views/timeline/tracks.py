"""The lanes of the time card as the page prints them (`time_card` on `main`): "You" always, and
each other lane that holds a stretch or a moment; each stretch and moment at its place, with the
moments its tip spans and their clock times in the board's zone; and on the legend how long the
lane held the work and its share.

Each id names its lane and the moment it begins (`ts-builders-1764061740000-1`), counted when
two begin at one moment, so that a refresh keeps it.

Stretches that overlap on one lane (two builders at one moment, the tester's last run beside the
writer's) each take a band of the lane's height, so that none covers another for the mouse or for
touch: a group is the stretches that overlap one after another, and each takes the lowest band
free at its start.
"""

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from lem.board.inputs.clock import stamp_second
from lem.board.inputs.task.timeline import Mark, Spell, Track
from lem.board.views.timeline import shapes, shares

if TYPE_CHECKING:
    from datetime import datetime

    from lem.board.views.activity.axis import Axis
    from lem.board.views.timeline.frame import Drawn, Frame
    from lem.board.views.world import Clock

MILLI = 1000
# A stretch's band among those it overlaps on its lane, and the count of bands of its group.
type Placed = tuple[int, int]
# A stretch with its place in the lane's order.
type Spot = tuple[int, shapes.Held]


class Chart(NamedTuple):
    """The card's axis, which places each stretch and moment, and the board's clock, whose zone
    gives each tip's clock times at each moment's own date."""

    scale: Axis
    clock: Clock


def tracks(found: list[Drawn], chart: Chart, frame: Frame) -> tuple[Track, ...]:
    """The card's lanes."""
    used = {each.lane for each in found}
    lanes = (
        lane for lane in shapes.LANES if lane.key == shapes.YOU or lane.key in used
    )
    return tuple(track(lane, found, chart, frame) for lane in lanes)


def track(lane: shapes.Lane, found: list[Drawn], chart: Chart, frame: Frame) -> Track:
    """One lane: its stretches and moments, and its share on the legend."""
    ids: Counter[str] = Counter()
    mine = [each for each in found if each.lane == lane.key]
    spells = spells_of(lane, mine, chart, ids)
    shown = tuple(
        mark(lane, each, chart, ids) for each in mine if isinstance(each, shapes.Moment)
    )
    legend = shares.legend(lane, found, frame)
    return Track(
        key=lane.key,
        label=lane.label,
        fill=lane.fill,
        spells=spells,
        bands=max((each.bands for each in spells), default=1),
        marks=shown,
        held=legend[0],
        held_title=legend[1],
    )


def spells_of(
    lane: shapes.Lane, mine: list[Drawn], chart: Chart, ids: Counter[str]
) -> tuple[Spell, ...]:
    """The stretches the lane held, each in its band."""
    held = [each for each in mine if isinstance(each, shapes.Held)]
    placed = banded(held)
    return tuple(
        spell(lane, each, chart, ids, band)
        for each, band in zip(held, placed, strict=True)
    )


def spell(
    lane: shapes.Lane,
    each: shapes.Held,
    chart: Chart,
    ids: Counter[str],
    placed: Placed,
) -> Spell:
    """A stretch the lane held, in its band of those it overlaps, with the moments its tip spans
    (to now while it runs) and their clock times."""
    left = chart.scale.place(each.start)
    band, bands = placed
    zone = chart.clock.zone
    return Spell(
        id=counted(ids, f"ts-{lane.key}-{milli(each.start)}"),
        left=left,
        width=round(chart.scale.place(each.end) - left, 3),
        band=band,
        bands=bands,
        live=each.live,
        head=f"{lane.label} · {each.head}",
        sub=each.sub or None,
        start=each.start,
        end=None if each.live else each.end,
        start_shown=stamp_second(each.start, chart.clock.now, zone),
        end_shown=None if each.live else stamp_second(each.end, each.start, zone),
    )


def banded(stretches: list[shapes.Held]) -> list[Placed]:
    """Each stretch's band and the count of bands of its group, in the order given."""
    placed: dict[int, Placed] = {}
    for group in groups(stretches):
        placed.update(closed(group_bands(group)))
    return [placed[place] for place in range(len(stretches))]


def groups(stretches: list[shapes.Held]) -> list[list[Spot]]:
    """The stretches by their start, in groups: one joins the group while it begins before the
    group's last end."""
    found: list[list[Spot]] = []
    reach: datetime | None = None
    for spot in sorted(enumerate(stretches), key=by_time):
        held = spot[1]
        if reach is None or held.start >= reach:
            found.append([])
            reach = held.end
        found[-1].append(spot)
        reach = max(reach, held.end)
    return found


def by_time(spot: Spot) -> tuple[datetime, datetime]:
    """A stretch's start, then its end."""
    return spot[1].start, spot[1].end


def group_bands(group: list[Spot]) -> dict[int, int]:
    """Each stretch of a group, by its place in the lane, with the lowest band whose last
    stretch ended by its start."""
    ends: list[datetime] = []
    taken: dict[int, int] = {}
    for place, held in group:
        band = free_band(ends, held.start)
        if band == len(ends):
            ends.append(held.end)
        else:
            ends[band] = held.end
        taken[place] = band
    return taken


def closed(taken: dict[int, int]) -> dict[int, Placed]:
    """A group's bands, each with the group's count of bands: the bands are taken in turn, so
    the count is one more than the highest."""
    count = max(taken.values()) + 1
    return {spot: (band, count) for spot, band in taken.items()}


def free_band(ends: list[datetime], start: datetime) -> int:
    """The lowest band whose last stretch ended by `start`, else a new band."""
    free = (band for band, end in enumerate(ends) if end <= start)
    return next(free, len(ends))


def mark(
    lane: shapes.Lane, each: shapes.Moment, chart: Chart, ids: Counter[str]
) -> Mark:
    """A moment on the lane."""
    return Mark(
        id=counted(ids, f"tm-{lane.key}-{milli(each.at)}"),
        left=chart.scale.place(each.at),
        head=f"{lane.label} · {each.head}",
        sub=each.sub or None,
        at=each.at,
        at_shown=stamp_second(each.at, chart.clock.now, chart.clock.zone),
    )


def counted(ids: Counter[str], key: str) -> str:
    """`key` with how many times it came so far."""
    ids[key] += 1
    return f"{key}-{ids[key]}"


def milli(moment: datetime) -> int:
    """A moment in milliseconds since the epoch."""
    return int(moment.timestamp() * MILLI)
