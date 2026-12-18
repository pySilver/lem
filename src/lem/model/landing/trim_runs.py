"""The places of each run of lines that a deletion removes (`trim_lines.removed`).

An alignment of two texts (`difflib`) gives one place for each removed run, but a run may slide
along equal lines and leave the same newer text: of two table rows that each open with
`pytest.param(`, the alignment may remove the second line of the first row to the first line of
the second. A trim is proven when one place of each run removes only allowed lines.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Rows = tuple[str, ...]
type Block = frozenset[int]
# Each run of lines a deletion removes, by every place of it that leaves the same newer text.
type Gone = tuple[tuple[Block, ...], ...]

UP = -1
DOWN = 1


def moved(old: Rows, run: range, by: int, room: range) -> range | None:
    """The run one line up (`UP`) or down (`DOWN`) when the line it takes, inside ROOM, equals
    the line it gives back; None otherwise."""
    taken = run.start - 1 if by == UP else run.stop
    given = run.stop - 1 if by == UP else run.start
    if taken not in room or old[taken] != old[given]:
        return None
    return range(run.start + by, run.stop + by)


def slid(old: Rows, run: range, by: int, room: range) -> Iterator[range]:
    """The run, then each place it slides to, one line at a time."""
    place: range | None = run
    while place is not None:
        yield place
        place = moved(old, place, by, room)


def places_of(old: Rows, run: range, room: range) -> tuple[Block, ...]:
    """Each place of a removed run inside ROOM that leaves the same newer text."""
    top = list(slid(old, run, UP, room))[-1]
    return tuple(frozenset(place) for place in slid(old, top, DOWN, room))


def rooms_of(runs: tuple[range, ...], size: int) -> list[range]:
    """The lines each run may slide over: from the end of the run before it to the start of
    the run after it, or to an end of the text of SIZE lines."""
    lows = [0, *(run.stop for run in runs)][:-1]
    highs = [*(run.start for run in runs), size][1:]
    return list(map(range, lows, highs, strict=True))


def gone_of(old: Rows, runs: tuple[range, ...]) -> Gone:
    """The places of each removed run of `old`."""
    pairs = zip(runs, rooms_of(runs, len(old)), strict=True)
    return tuple(places_of(old, *pair) for pair in pairs)
