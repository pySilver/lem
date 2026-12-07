"""Why Lem closed a page of an ask, as `lem ask page` reports it
(`docs/plans/2026-12-05-one-question-one-place.md`, task 2 and its decision "A page's record keeps
today's ends").

The record writes `stopped` for every close of Lem's, so that a `lem ask page` of Lem 0.4.23 that
still runs after the update ends as it did. The report, which is no record, reads the cause from
what is on record beside that end, over the questions the page shows: a question that "go alone", or
the "busy" of Lem 0.4.26, withdrew (`went_alone`) is `stopped`, the one report of that word; a
question answered, by his words typed in the terminal or, for an ask of Lem 0.4.23, by his reply in
the Inbox, is `answered`; any other close (`lem ask close` of a parked or dropped task, the criteria
asked again over the page) is `withdrawn`.
"""

from typing import TYPE_CHECKING, Literal

from lem.model.asks import page_end

if TYPE_CHECKING:
    from lem.records.asks import Ask

# What `lem ask page` reports of a page's end: the record's ends, but Lem's stop by its cause.
type Report = Literal["answered", "dismissed", "stopped", "withdrawn"]


def cause_of(ask: Ask, number: int) -> Report:
    """Why Lem closed the page `number` of `ask`, read from the questions it shows."""
    keys = frozenset(page_end.keys_of(ask, number))
    shown = [one for one in ask.questions if str(one.number) in keys]
    if any(one.went_alone for one in shown):
        return "stopped"
    if any(one.state == "answered" for one in shown):
        return "answered"
    return "withdrawn"
