"""The reasons a pull request is not green as a person reads them: the words on record, each
decision of the experts with the count of those who answered (`green_words.counted_by`).

The words on record count the experts named, and the digest of the owner's approval holds them
(`merge_texts.digest_of`), so they stay as they are and each place that shows a reason asks here.
A line is replaced only when it equals the whole line `green` writes for the record now: a
reason in the words of another release, or a reason that quotes a decision, stays as it is."""

from typing import TYPE_CHECKING

from lem.model.landing import green, green_owner, green_words, merge_texts
from lem.records.decisions import CriterionChanged, Taken

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record


def shown(record: Record, reasons: tuple[str, ...]) -> tuple[str, ...]:
    """Each of `reasons`, the words of the record of the task, as a person reads it; before
    a reader puts it on one line."""
    counted = counted_lines(record)
    return tuple(counted.get(line, line) for line in reasons)


def now(record: Record, world: World | None = None) -> tuple[str, ...]:
    """The reasons the proposal is not green, read again now (`merge_texts.reasons_now`), as a
    person reads them."""
    return shown(record, merge_texts.reasons_now(record, world))


def counted_lines(record: Record) -> dict[str, str]:
    """The line of each decision and of each change of a criterion with the experts counted,
    by the same line in the digest's words."""
    found: dict[str, str] = {}
    who = green_words.counted_by
    for one in record.task.decisions:
        if isinstance(one, Taken):
            found[green_owner.decided(one)] = green_owner.decided(one, who)
        elif isinstance(one, CriterionChanged):
            line = green.changed_words(record, one)
            found[line] = green.changed_words(record, one, who)
    return found
