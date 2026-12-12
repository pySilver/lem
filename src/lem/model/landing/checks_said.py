"""The lines of the checks for the owner and the board: the end of a run, a run that goes on
too long, the end a session that did not start the run reads, a run that waits, and the line
of a test run that waits, which its agent reads on standard error. None asks a question."""

from pathlib import Path
from types import MappingProxyType
from typing import Literal

from lem.kernel import clock
from lem.model.landing import checks_next
from lem.records.base import Frozen, Moment

type Ending = Literal["passed", "red", "refused", "stopped"]
# Why the first in the line goes before a run. "landing" no longer comes, since each kind of run
# looks only at its own kind; it stays, for the journal holds waits of the release before with
# it (AGENTS.md, the two-release rule).
type Behind = Literal["landing", "wanted", "longer", "first"]
# The checks are overdue when they run more than this many times as long as their last
# finished run: the owner's "three times longer than their last finished run" (criterion 5 of
# the plan 2026-11-19-landing-in-the-background).
OVERDUE_TIMES = 3
# And only after they ran for at least this many seconds: a last run of 0 or 1 second (a
# stand-in such as `true`, rounded under load) is no measure, and three times it passed while
# five Python steps started (the guards check under tests/all.sh, load-gate-default-forty,
# 2026-11-22). The minute is the criterion of the task overdue-race-after-one-second-run
# (2026-11-22), a guess that no real suite of the checks ends in under a minute, not a
# measurement.
OVERDUE_FLOOR = 60
NOTHING = checks_next.NOTHING
# The change of the test runs' count, on this machine only, as a waiting test run names it.
SLOTS = "lem settings set load.slots N --machine"
# The words of a wait of the running checks for the serial lock (the tests that run one at a
# time on a machine: Lem's browser tests, a project's `checks.serial`), and of its end
# (`CheckWait.serial`).
SERIAL = MappingProxyType(
    {
        "wait": "the checks wait for the tests that run one at a time",
        "end": "the checks waited for the tests that run one at a time, and run them",
    }
)
# When a run that waits starts, in the words after "they start": the place and the turn decide,
# never the load.
FREE = "when a place is free"
# The words of a wait behind another run: the first in the line is a landing and this run a
# test run (a wait of the release before), the first is one another task waits for and this run
# is not, its wait began earlier, or the two began at one moment.
BEHIND_WHY = MappingProxyType(
    {
        "landing": "which is a landing",
        "wanted": "which another task waits for",
        "longer": "which waits longer",
        "first": "which is first in the line",
    }
)


class Wait(Frozen, frozen=True, kw_only=True):
    """Why a run waits at the gate: for a place of its kind, with the machine's places and how
    many are held, or for its turn behind the first in the line, its repository when not this
    one, and why it goes first; `unread` names each repository whose state did not read at this
    look. `load` is the load at the look, which the journal keeps and no word of the wait names:
    the load decides no start. `after` and `starts_in` are a landing's wait of the release before
    for its turn to start, a minute after the last start, which `checks_waits.shown` reads from
    the journal and the gate makes no more."""

    load: float
    places: int | None = None
    held: int | None = None
    behind: str | None = None
    behind_repo: str | None = None
    why: Behind | None = None
    unread: tuple[str, ...] = ()
    after: str | None = None
    starts_in: int | None = None

    def taken(self) -> str:
        """The places held, in the words after "wait for a place: "."""
        return f"{self.held} of {self.places} are held"

    def said(self, slug: str) -> str:
        """The line of the wait, for the owner and the board, before what did not read: a place
        or a turn, never the load."""
        if self.behind:
            other = self.behind
            if self.behind_repo:
                other = f"{self.behind} of {Path(self.behind_repo).name}"
            words = BEHIND_WHY[self.why or "first"]
            return (
                f"{slug}: the checks wait for their turn behind {other}, {words}; they start "
                f"after it, {FREE}"
            )
        if self.held is not None:
            return f"{slug}: the checks wait for a place: {self.taken()}; they start {FREE}"
        return f"{slug}: the checks wait for their turn; they start {FREE}"

    def level(self) -> str:
        """What a test run waits for, as its agent reads it: one of the test runs that hold
        their places to end, or its turn."""
        if self.held is not None:
            return self.counted()
        return "waits for its turn"

    def counted(self) -> str:
        """The wait of a test run for a place of the test runs, as its agent reads it: which
        count, how to change it on this machine, and that the run starts by itself."""
        ends = f"waits for one of the {self.held} test runs to end"
        if self.held != self.places:
            ends = f"{ends}, {self.places} go at one time"
        return (
            f"{ends}; {SLOTS} changes the count on this computer only; it starts by "
            "itself when one ends"
        )


def ended(
    slug: str,
    outcome: Ending,
    failed: tuple[str, ...] = (),
    refused: str | None = None,
    *,
    after: checks_next.After | None = None,
) -> str:
    """The one line at the end of a run: the result and what comes next. `failed` names the red
    commands, `refused` what the checks refused, and `after` the step due after a passed run
    (`checks_next.py`)."""
    if outcome == "passed":
        return checks_next.line(slug, after)
    if outcome == "red":
        named = " and ".join(failed or ("a command",))
        return f"{slug}: the checks are red on {named}; a builder repairs it, {NOTHING}"
    if outcome == "refused":
        why = refused or "the step met an error"
        return f"{slug}: the checks refused the change: {why}; a builder repairs it, {NOTHING}"
    return f"{slug}: the checks were stopped; the landing waits for your word"


def duration(seconds: float) -> str:
    """Seconds in the words a person reads: `26 s`, `4 min 26 s`, `14 min`."""
    minutes, rest = divmod(int(seconds), 60)
    if not minutes:
        return f"{rest} s"
    if rest:
        return f"{minutes} min {rest} s"
    return f"{minutes} min"


def overdue(seconds: int | None, last: int | None) -> str | None:
    """The line of a run that has gone on for `seconds`, more than OVERDUE_TIMES as long as
    the last finished one and at least OVERDUE_FLOOR seconds; None while it is not overdue."""
    if seconds is None or last is None:
        return None
    if seconds < OVERDUE_FLOOR or seconds <= OVERDUE_TIMES * last:
        return None
    took, before = duration(seconds), duration(last)
    return (
        f"the checks run for {took}, more than three times their last run of {before}; "
        '"stop the checks" stops them'
    )


def resumed(slug: str, at: Moment, outcome: Ending) -> str:
    """The line for a session that did not start the run: its result, as past, and the next
    step as it is now. A stopped run waits for the owner's word; after any other, the landing
    goes on from its first step, as after a cut-off."""
    after = (
        "the landing waits for your word"
        if outcome == "stopped"
        else "the landing goes on from its first step, as after a cut-off"
    )
    when = clock.minute(at)
    return f"{slug}: its last run of the checks ended at {when}, {outcome}; {after}"


def waiting(slug: str, wait: Wait) -> str:
    """The one line of a run that waits, for the owner and the board."""
    unread = (
        f"; the state of {Path(repo).name} does not read, so its landings count as wanted "
        "by no task"
        for repo in wait.unread
    )
    return wait.said(slug) + "".join(unread)


def fenced(wait: Wait, position: int) -> str:
    """The one line of a test run that waits, for its agent: what it waits for (`Wait.level`),
    then the runs ahead of it in the line (`position` counts from 1)."""
    ahead = position - 1
    if ahead == 1:
        rest = "1 run waits before this one"
    elif ahead:
        rest = f"{ahead} runs wait before this one"
    else:
        rest = "no run waits before this one"
    return f"{wait.level()}; {rest}"
