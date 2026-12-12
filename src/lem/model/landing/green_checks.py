"""The reasons of green that the checks give (`main:land.not_green`): commands the branch
brought, a run that did not pass, a criterion whose test nobody saw fail on the base and pass on
the tip, and a criterion's test that the base broke whose command is no longer on its line
(`repaired.gone`), save one the newest review named out of reach. A lowered bar is the review's
(`bar.py`)."""

from typing import TYPE_CHECKING

from lem.model.landing import green_reason, repaired
from lem.model.landing.review import newest
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.landing.checks import Checked
    from lem.records.record import Record

NOT_PASSED = "the checks did not pass"
DROPPED = (
    "the test of criterion {0} that the base broke, `{1}`, is no longer on its line"
)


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
    return (green_reason.made("own-checks", text, facts=(named,)),)


def checks(landing: Landing) -> tuple[green_reason.Reason, ...]:
    """The reasons of the checks: the branch's own commands, and a run that did not pass."""
    checked = landing.checked
    failed = (green_reason.made("not-passed", NOT_PASSED),)
    if checked is None:
        return failed
    passed = () if checked.outcome == "passed" else failed
    return own(checked) + passed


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
            facts=(criterion.number,),
        )
        for criterion in record.task.criteria.criteria
        if criterion.tests and criterion.number not in seen
    )


def dropped(record: Record) -> tuple[green_reason.Reason, ...]:
    """A criterion's test that Lem named as broken by the base whose command is no longer on
    its criterion's test lines: a repair that dropped the proof Lem named. A test the newest
    review named out of reach (`trimmed`) is none: its deletion is the review's finding, and
    the request stays green (the owner's ruling "A test only for a break worth catching")."""
    return tuple(
        green_reason.made(
            "dropped",
            DROPPED.format(test.criterion, test.command),
            str(test.criterion),
            facts=(test.criterion, test.command),
        )
        for test in repaired.gone(record)
        if not trimmed(record, test)
    )


def trimmed(record: Record, test: repaired.Named) -> bool:
    """Whether the newest answered review named `test` out of reach: an entry of its
    criterion in one of its files, whose deletion that review covers."""
    review = newest(record.landing or Landing())
    found = review.out_of_reach if review else ()
    return any(
        entry.criterion == test.criterion and entry.path in test.files
        for entry in found
    )
