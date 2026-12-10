"""The spacing of the landings' starts on one machine with a nonzero start number. A landing that
is first of the landings in the line, with a place free and the load below the start number, starts
no sooner than SPACING seconds after the last landing started, of any repository, and each
landing behind a first that waits for that gap alone waits for its turn too. The load average of
one minute needs about that long to show a run that started, so that a burst of landings does not
pass the gate in the same seconds at a load that shows none of them. Test runs are not spaced.

The last start is the file `load.last` of Lem's home (`app/landing/checks_started.py`), which a
landing's start writes under the hold of `load.lock`. The gap is measured on the wall clock, the
gauges' `time.time`: a step of that clock lets one landing start without its gap, as a landing
with no spacing would.
"""

from lem.model.landing import checks_line
from lem.records.base import Frozen

# The least time between two landings' starts on one machine, in seconds: the one-minute load
# average that the gate reads (`os.getloadavg()[0]`), a guess, not a measurement.
SPACING = 60.0


class LastStart(Frozen, frozen=True, kw_only=True):
    """The last start of a landing on the machine, as `load.last` holds it: when, in seconds of
    the epoch with their fraction, its task and the main checkout of its repository."""

    at: float
    task: str
    repo: str

    def gap(self, now: float) -> checks_line.Look | None:
        """The wait of a landing that would start at `now`, less than SPACING seconds after this
        start: for its turn, after this start's task, with the seconds left; None when SPACING
        seconds passed, or when the clock reads a moment before this start."""
        since = now - self.at
        if since < 0 or since >= SPACING:
            return None
        return checks_line.Look(
            go=False, reason="after", after=self.task, left=SPACING - since
        )


def turned(
    line: checks_line.Line,
    own: checks_line.Entry,
    levels: checks_line.Levels,
    room: checks_line.Room | None,
    gap: checks_line.Look | None,
) -> checks_line.Look:
    """One look of the run `own` (`checks_line.look`), with the gap of the landings' starts
    (`gap`, None for a test run or when the last start is SPACING seconds ago): a run that would
    start, or that waits behind a first that would start, waits for its turn instead; any other
    wait stays as it is."""
    found = checks_line.look(line, own, levels, room)
    if gap is None or found.go:
        return gap or found
    if found.reason != "behind":
        return found
    first = checks_line.ours(line, own)[0]
    return gap if checks_line.look(line, first, levels, room).go else found


def pause(look: checks_line.Look, every: float) -> float:
    """The pause before the next look: `every`, or less when the turn of a run that waits for
    it comes sooner."""
    if look.left is None:
        return every
    return min(every, look.left)
