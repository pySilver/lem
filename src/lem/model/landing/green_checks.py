"""The reasons of green that the checks give (`main:land.not_green`): commands the branch
brought, a run that did not pass, a lowered bar whose reason the review does not hold, with the
builder's reason and the review's answer, and a criterion whose test nobody saw fail on the base
and pass on the tip."""

from typing import TYPE_CHECKING

from lem.model.landing import green_reason
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.landing.checks import Checked, Lowered
    from lem.records.record import Record

NOT_PASSED = "the checks did not pass"


def own(checked: Checked) -> tuple[green_reason.Reason, ...]:
    """The reason of checks the change brought: the main checkout names none, so every
    later task is checked by these."""
    if not checked.own_checks:
        return ()
    named = ", ".join(
        f"`{outcome.command}`" for outcome in checked.outcomes if not outcome.serial
    )
    text = (
        "the checks came with this change: the main checkout's settings name no "
        f"command of the checks, and the branch's .lem/settings.toml brings {named}. "
        "Read the checks once: every later task is checked by them"
    )
    return (green_reason.made("own-checks", text),)


def lowered_line(lowered: Lowered) -> str:
    """A lowered bar as a reason: the file and how, the builder's reason, the review's
    answer or that no review said anything of it."""
    builder = lowered.reason or "no reason given."
    said = lowered.reviewer
    answer = f"The review: {said}" if said else "No review said anything of it."
    where = f"`{lowered.path}` ({lowered.how})"
    return f"the bar is lower in {where}. The builder: {builder} {answer}"


def checks(landing: Landing) -> tuple[green_reason.Reason, ...]:
    """The reasons of the checks: the branch's own commands, a run that did not pass, and
    each lowered bar whose reason the review does not hold: one it held is the reviewers'
    judgment, and one no review gave a verdict on stays the owner's to read."""
    checked = landing.checked
    failed = (green_reason.made("not-passed", NOT_PASSED),)
    if checked is None:
        return failed
    passed = () if checked.outcome == "passed" else failed
    marks = [mark(one) for one in checked.lowered]
    lowered = tuple(
        lowered_reason(one, alike=marks.count(mark(one)))
        for one in checked.lowered
        if one.holds is not True
    )
    return own(checked) + passed + lowered


def lowered_reason(lowered: Lowered, *, alike: int) -> green_reason.Reason:
    """A lowered bar as a reason and its key, unproven when the run lowered `alike` bars that
    the record names alike."""
    return green_reason.made(
        "lowered", lowered_line(lowered), mark(lowered), unproven=alike > 1
    )


def mark(lowered: Lowered) -> str:
    """Which lowered bar it is, as the record names it: its file, how the bar is lower, and
    the marked line where the run kept one."""
    named = f"{lowered.path}: {lowered.how}"
    return f"{named}: {lowered.line}" if lowered.line else named


def shown(record: Record) -> tuple[green_reason.Reason, ...]:
    """A criterion with a test that nobody saw fail on the base and pass on the tip."""
    checked = (record.landing or Landing()).checked
    runs = checked.criteria if checked else ()
    seen = {done.criterion for done in runs if done.red_on_base and done.green_on_tip}
    return tuple(
        green_reason.made(
            "untested",
            f"criterion {criterion.number}'s test was not seen to fail on the base and "
            "pass on the tip",
            str(criterion.number),
        )
        for criterion in record.task.criteria.criteria
        if criterion.tests and criterion.number not in seen
    )
