"""A duty of the board server: the look at how the last move of Lem's own build of `main` ended
(`main/moved` in Lem's home folder, `app/main_build/ended.py`; the plan
fresh-lem-after-each-merge, task 3).

While the switch says `main` and the last move failed, every workspace's board shows its problem,
with `lem use main` as the way to run the move again; the next move that ends whole clears it at
the next tick. The server's log says each end once, whichever workspace's tick read it first: the
end is the Mac's, not a workspace's, so the line is not said again for each board. On a Mac that
runs the release, an end left from the days of `main` shows nothing.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.main_build import ended
from lem.board.duties.context import said
from lem.hooks import switch
from lem.kernel import clock

if TYPE_CHECKING:
    from lem.board.duties.context import Duty

PROBLEM = "main-build"
NAME = "Lem's own build of main"
FIX = "The owner runs `lem use main` to run the move again."
# The length of a commit as the board shows it.
SHORT = 9


@dataclass
class Said:
    """The last end of a move that the server's log said."""

    end: ended.Ended | None = None


SAID = Said()


def tick(duty: Duty) -> None:
    """Show the last move's failure as the board's problem while the switch says `main`, and
    forget it once a move ends whole; say each new end in the server's log."""
    home = duty.here.home
    if home is None:
        return
    end = ended.read(home)
    told(end)
    failure = failure_of(str(home), end)
    if failure is None:
        duty.kept.problems.pop(PROBLEM, None)
        return
    duty.kept.problems[PROBLEM] = problem_of(failure)


def told(end: ended.Ended | None) -> None:
    """Say the end `end` in the server's log when the log did not say it yet."""
    if end is not None and end != SAID.end:
        SAID.end = end
        said(NAME, line_of(end))


def failure_of(home: str, end: ended.Ended | None) -> ended.Ended | None:
    """The end `end` while it is a failure the board shows: the switch of Lem's home folder
    `home` says `main`."""
    if end is None or end.done:
        return None
    return end if switch.runs(home) == switch.MAIN else None


def line_of(end: ended.Ended) -> str:
    """The server's log line of the end `end`."""
    at = clock.minute(end.at)
    if end.done:
        return f"the move of {at} ended whole, and the build runs at {end.commit}"
    return f"the move of {at} failed: {end.why}"


def problem_of(end: ended.Ended) -> str:
    """The board's problem of the failed move `end`."""
    short = (end.commit or "")[:SHORT]
    went = f" to {short}" if short else ""
    at = clock.minute(end.at)
    why = (end.why or "it said no words").rstrip(".")
    return f"{NAME} stays at the commit it had: its move{went} at {at} failed. {why}. {FIX}"
