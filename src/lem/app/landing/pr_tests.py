"""The first lines of the standard track's checks (`main:land.criteria_check_line`,
`polished`): each command; how many criteria's tests pass on the branch and fail on the base
commit, whether the checks took them from an earlier run, and how many criteria have no test;
what the polish pass did; the personas' read; the scout; the grilling; and the cause."""

from typing import TYPE_CHECKING

from lem.app.landing import pr_checks, pr_read, pr_unread
from lem.model.criteria import grill_lines
from lem.model.landing import checks_result
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.records.record import Record

SHORT = 9
SCOUT = (
    "- the criteria were written from the scout's facts of the code, read during the "
    "interview"
)
LINE = "- the tests of the criteria: {0} pass on the branch and fail on the base commit"
GRILLED = "- the criteria were grilled against the code before the owner's yes:"


def taken(record: Record) -> str:
    """The part of the criteria's line that says the checks took the tests' run from an
    earlier run of the same inputs at its commit; empty when they ran them."""
    checked = (record.landing or Landing()).checked
    runs = checked.criteria if checked else ()
    commit = next((run.taken_at for run in runs if run.taken_at), None)
    if commit is None:
        return ""
    short = commit[:SHORT]
    return f", taken from the earlier run at {short}, and not run again"


def criteria_line(record: Record) -> str:
    """How many criteria's tests pass on the branch and fail on the base commit, and how
    many criteria have no test."""
    checked = (record.landing or Landing()).checked
    runs = checked.criteria if checked else ()
    shown = sum(1 for run in runs if run.red_on_base and run.green_on_tip)
    return LINE.format(shown) + taken(record) + untested(record)


def untested(record: Record) -> str:
    """The part of the criteria's line that counts the criteria with no test."""
    without = sum(1 for found in record.task.criteria.criteria if found.no_test)
    has = "criterion has" if without == 1 else "criteria have"
    return f"; {without} {has} no test" if without else ""


def polish_line(landing: Landing) -> str:
    """The polish pass: its commits and the items it filed."""
    polished = landing.polished
    if polished is None:
        return "- the polish pass: none is on record"
    count, filed = polished.commits, len(polished.filed)
    commits = "commit" if count == 1 else "commits"
    nouns = "item" if filed == 1 else "items"
    return f"- the polish pass: {count} {commits}, {filed} {nouns} filed in the backlog"


def scout(record: Record) -> tuple[str, ...]:
    """The criteria were written from the scout's facts: no path, the forge has no file of
    this machine."""
    scouted = any(span.name == "scout" for span in record.task.spans)
    return (SCOUT,) if scouted else ()


def grilled(record: Record) -> Lines:
    """The grilling of the criteria before his yes, against the criteria of the newest
    approval: Lem's lines, then what the agents wrote in one fenced block of literal text;
    nothing when no grilling ran."""
    task = record.task
    told = grill_lines.told(task, grill_lines.approved_marks(task))
    if told.grilling is None:
        return ()
    block = (told.block or "").splitlines()
    checks = (f"  - {line}" for line in told.checks)
    return (GRILLED, *checks, *(f"  {line}" for line in block))


def first(record: Record) -> Lines:
    """The checks before the bar: each command of the newest run, the criteria's tests, the
    polish pass, the personas' read and what changed after it, the scout, the grilling, and the
    cause."""
    landing = record.landing or Landing()
    tests = (criteria_line(record), polish_line(landing))
    read = (pr_read.read_line(record), *pr_unread.unread(record))
    read += scout(record)
    read += grilled(record)
    cause = pr_checks.cause(record, before=True)
    ran = pr_checks.commands(checks_result.of(record))
    return (*ran, *tests, *read, *cause)
