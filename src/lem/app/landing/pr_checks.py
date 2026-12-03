"""The checks in the pull request's text (`main:land.pr_text`, `criteria_check_line`,
`polished`): each command with what it returned, the check of the criteria, the polish pass,
the cause a bug's investigation found, the bar as the review judged it (`model/landing/bar.py`),
and the size of the change."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.landing import bar, green_words

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.records.landing.checks import Checked, Outcome
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Named
    from lem.records.record import Record

NO_REVIEW = "- the bar: no review judged it"
NO_BAR = "- the bar: the review found no lowered bar"
UNJUDGED = "- the bar: no review of this release judged it"
VERDICTS = MappingProxyType(
    {True: "the reason holds", False: "the reason does not hold", None: "no verdict"}
)


def command_line(outcome: Outcome) -> str:
    """A command with what it returned last, or its exit when it printed nothing."""
    serial = " (serial, under the lock)" if outcome.serial else ""
    said = outcome.last or f"exit {outcome.exit}"
    return f"- check, `{outcome.command}`{serial}: {said}"


def commands(checked: Checked | None) -> Lines:
    """Each command of the checks, in the order they ran."""
    return tuple(map(command_line, checked.outcomes if checked else ()))


def cause(record: Record, *, before: bool) -> Lines:
    """The cause a bug's investigation found, with its place; none for a question."""
    found = record.task.investigation
    if found is None or found.kind != "fix" or not found.line:
        return ()
    where = f" ({found.where})" if found.where else ""
    when = " before the build" if before else ""
    return (f"- the cause, as the investigation{when} found it: {found.line}{where}",)


def lowered_lines(landing: Landing) -> Lines:
    """The bar: each lowered bar the newest answered review found, with the builder's reason
    and the review's verdict and sentence; or that it found none, that no review of this
    release judged it, or that no review judged it."""
    found = bar.listed(landing)
    if found is None:
        return (NO_REVIEW if bar.newest(landing) is None else UNJUDGED,)
    if not found:
        return (NO_BAR,)
    return ("- the bar is lowered, with these reasons:", *map(reasoned, found))


def reasoned(one: Named) -> str:
    """One lowered bar, at its line where the review named one, with the builder's reason
    and the review's verdict and sentence."""
    why = green_words.reason(one.reason or bar.NO_REASON)
    verdict = VERDICTS[one.holds]
    return f"  - {located(one)}: {why}. The review: {verdict}: {one.why}"


def located(one: Named) -> str:
    """A lowered bar's file, at its line where the review named one, and what it is."""
    where = f"{one.name}:{one.line}" if one.line else one.name
    return f"`{where}` ({one.what})"


def size(checked: Checked | None) -> str:
    """The size of the change: its files and changed lines."""
    found = checked.size if checked else None
    if found is None:
        return "- size: ? files, ? changed lines"
    return f"- size: {found.files} files, {found.lines} changed lines"
