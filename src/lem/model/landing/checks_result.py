"""The result of the newest run of the checks: the one rule that says whether the checks are green,
which the board's marks, tags and stats and the pull request's body read, so that the two cannot
disagree (`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`, task 1).

The run's result, not each command alone, says green: a run that the check of the criteria refused
after every command passed is refused, and a stop before the first command is stopped.

- The newest `CheckEnd` of the journal gives the outcome, the tip and the length. The commands of
  `landing.checked` are its commands when the two carry the same run id (`run`), which
  `app/landing/checks_kept.py` (`end_of`) writes into both from one verdict. An end and a run of
  the release before carry none: they pair when the tip, the order and the outcome agree. A run id
  on one side and none on the other pairs nothing. An end that pairs nothing gives its own
  commands, with their exits where it kept them.
- A stop at the gate writes only a stopped end, and keeps the run before it on record
  (`app/landing/checks_ready.py`, `stopped_before`; `model/landing/begin.py`, `again`): that end
  pairs nothing, so its result is stopped, with no command.
- With no end in the journal, `landing.checked` alone gives the result.
- While a run that began after the newest end goes on, there is no result: the start of the run
  takes the run before it out of force (`checks_ready.began`).

A run's start is the start of its `checks` span, the one whose end is the run's end
(`checks_record.checked`); `CheckEnd.at` less its seconds comes up to two seconds late. A refused
run's reason is the end's `refused`, or, for an end of the release before, its line with the slug
taken off."""

import re
from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from lem.records.base import Frozen, Moment, Sha, TaskPath
from lem.records.journal.landing import CheckEnd

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.journal.landing import CommandEnd
    from lem.records.landing.checks import Checked, Outcome
    from lem.records.record import Record
    from lem.records.work import Span

type Ending = Literal["passed", "red", "refused", "stopped"]

# The span a run of the checks holds, from its start to its end.
CHECKS = "checks"
# The head of a run's result, by its outcome.
HEADS = MappingProxyType(
    {
        "passed": "The checks passed",
        "red": "The checks are red",
        "refused": "The checks refused the change",
        "stopped": "The checks were stopped",
    }
)
# Lem's line of a run names its task first (`SLUG: the checks passed`).
NAMED = re.compile(r"^[a-z0-9-]+: ")


class Ran(Frozen, frozen=True, kw_only=True):
    """One command of the run: the command, whether it passed, its exit (None where the end of
    the release before kept none), its last line whole, the file of its whole output, and
    whether it ran under the serial lock."""

    command: str
    passed: bool
    exit: int | None = None
    last: str = ""
    output: TaskPath | None = None
    serial: bool = False


class RunResult(Frozen, frozen=True, kw_only=True):
    """The result of a run of the checks: its outcome, the tip it ran on, its start and its end,
    how long it ran, its commands, the reason a refused run gives, and its run id."""

    outcome: Ending
    tip: Sha | None = None
    start: Moment | None = None
    end: Moment | None = None
    seconds: int | None = None
    commands: tuple[Ran, ...] = ()
    reason: str | None = None
    run: str | None = None

    @property
    def green(self) -> bool:
        """Whether the run passed: the one green of the checks."""
        return self.outcome == "passed"

    @property
    def failed(self) -> tuple[Ran, ...]:
        """The commands that did not pass."""
        return tuple(one for one in self.commands if not one.passed)


def of(record: Record) -> RunResult | None:
    """The result of the newest run of the checks of `record`; None when no run ended, or while
    a run that began after the newest end goes on."""
    checked = record.landing.checked if record.landing else None
    end = newest(record)
    if end is None:
        return None if checked is None else alone(checked)
    if began_after(record.task.spans, end):
        return None
    paired = checked if checked is not None and pairs(checked, end) else None
    return ended(end, record.task.spans, paired)


def ended(
    end: CheckEnd, spans: tuple[Span, ...] = (), checked: Checked | None = None
) -> RunResult:
    """The result of the run that `end` closed, with the start of its span among `spans`, and
    the commands of `checked` when it is that run's (`pairs`), else the end's own."""
    if checked is None:
        commands = tuple(map(command_of, end.commands))
        start = start_of(spans, end.at)
    else:
        commands = tuple(map(ran_of, checked.outcomes))
        start = start_of(spans, end.at) or checked.at
    return RunResult(
        outcome=end.outcome,
        tip=end.tip,
        start=start,
        end=end.at,
        seconds=end.seconds,
        commands=commands,
        reason=reason_of(end),
        run=end.run,
    )


def alone(checked: Checked) -> RunResult:
    """The result of a run on record with no end in the journal."""
    return RunResult(
        outcome=checked.outcome,
        tip=checked.tip,
        start=checked.at,
        commands=tuple(map(ran_of, checked.outcomes)),
        run=checked.run,
    )


def newest(record: Record) -> CheckEnd | None:
    """The newest end of the checks in the journal."""
    ends = (entry for entry in reversed(record.journal) if isinstance(entry, CheckEnd))
    return next(ends, None)


def pairs(checked: Checked, end: CheckEnd) -> bool:
    """Whether `checked` is the run that `end` closed: the same run id; or, with no run id on
    either side (the release before wrote none), the same tip and outcome, the run on record
    begun no later than the end."""
    if checked.run or end.run:
        return checked.run == end.run
    return (
        checked.tip == end.tip
        and checked.outcome == end.outcome
        and checked.at <= end.at
    )


def began_after(spans: Iterable[Span], end: CheckEnd) -> bool:
    """Whether a run of the checks began after the end `end` and goes on."""
    named = (span for span in spans if span.name == CHECKS)
    going = (span for span in named if span.end is None)
    return any(span.start > end.at for span in going)


def start_of(spans: Iterable[Span], at: Moment) -> Moment | None:
    """The start of the `checks` span that ended at `at`, the run's end."""
    named = (span for span in spans if span.name == CHECKS)
    return next((span.start for span in named if span.end == at), None)


def reason_of(end: CheckEnd) -> str | None:
    """What a refused run gives as its reason: the end's `refused`, or, for an end of the
    release before, its line with the slug taken off; None for a run that was not refused."""
    if end.outcome != "refused":
        return None
    if end.refused is not None:
        return end.refused
    return NAMED.sub("", end.say) or None


def ran_of(outcome: Outcome) -> Ran:
    """A command of the run on record."""
    return Ran(
        command=outcome.command,
        passed=outcome.passed,
        exit=outcome.exit,
        last=outcome.last,
        output=outcome.output,
        serial=outcome.serial,
    )


def command_of(command: CommandEnd) -> Ran:
    """A command of an end, with the exit it kept."""
    return Ran(
        command=command.name,
        passed=command.passed,
        exit=command.exit,
        last=command.last,
        output=command.output,
    )
