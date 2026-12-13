"""The checks in the proposal's details (`pr_text.details`, `main:land.pr_text`,
`criteria_check_line`, `polished`): each command of the newest run of the checks
(`model/landing/checks_result.py`) with what it gave and its last line whole in a closed fold
(`model/landing/checks_fold.py`), the check of the criteria, the polish pass, the cause a bug's
investigation found, the bar as the review judged it (`model/landing/bar.py`), and the size of the
change."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.landing import bar, checks_fold, green_words

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.model.landing.checks_result import Ran, RunResult
    from lem.records.landing.checks import Checked
    from lem.records.landing.record import Landing
    from lem.records.record import Record

NO_REVIEW = "- the bar: no review judged it"
NO_BAR = "- the bar: the review found no lowered bar"
UNJUDGED = "- the bar: no review of this release judged it"
VERDICTS = MappingProxyType(
    {True: "the reason holds", False: "the reason does not hold", None: "no verdict"}
)


def command_line(ran: Ran) -> Lines:
    """A command with what it gave, passed or failed with its exit, then its last line whole in
    a closed fold of its list item when it printed one."""
    serial = " (serial, under the lock)" if ran.serial else ""
    said = checks_fold.said(ran)
    line = f"- check, `{ran.command}`{serial}: {said}"
    return (line, *checks_fold.folds((ran,)))


def commands(newest: RunResult | None) -> Lines:
    """Each command of the run `newest`, in the order they ran."""
    ran = newest.commands if newest else ()
    return tuple(line for one in ran for line in command_line(one))


def cause(record: Record, *, before: bool) -> Lines:
    """The cause a bug's investigation found, with its place; none for a question."""
    found = record.task.investigation
    if found is None or found.kind != "fix" or not found.line:
        return ()
    where = f" ({found.where})" if found.where else ""
    when = " before the build" if before else ""
    return (f"- the cause, as the investigation{when} found it: {found.line}{where}",)


def lowered_lines(landing: Landing) -> Lines:
    """The bar: one line for each file with a lowered bar the newest answered review found,
    with its count, the builder's reason and the review's verdict and sentence; or that it
    found none, that no review of this release judged it, or that no review judged it."""
    found = bar.listed(landing)
    if found is None:
        return (NO_REVIEW if bar.newest(landing) is None else UNJUDGED,)
    if not found:
        return (NO_BAR,)
    lines = map(reasoned, bar.grouped(found))
    return ("- the bar is lowered, with these reasons:", *lines)


def reasoned(group: bar.Group) -> str:
    """The lowered bars of one file: the file with their count, and the builder's reason and
    the review's verdict and sentence of the entry it shows (its first whose reason the review
    does not hold, else its first)."""
    shown = group.shown
    why = green_words.reason(shown.reason or bar.NO_REASON)
    verdict = VERDICTS[shown.holds]
    return f"  - {located(group)}: {why}. The review: {verdict}: {shown.why}"


def located(group: bar.Group) -> str:
    """A file's lowered bars: one entry at its line where the review named one, with its
    count and what it is; more than one by the file and their counts alone, which keeps the
    fold of the checks short when a branch deletes many tests."""
    shown = group.shown
    if group.count == 1:
        where = f"{shown.name}:{shown.line}" if shown.line else shown.name
        return f"`{where}` ({bar.counted(group)}, {shown.what})"
    return f"`{group.name}` ({bar.counted(group)})"


def size(checked: Checked | None) -> str:
    """The size of the change: its files and changed lines."""
    found = checked.size if checked else None
    if found is None:
        return "- size: ? files, ? changed lines"
    return f"- size: {found.files} files, {found.lines} changed lines"
