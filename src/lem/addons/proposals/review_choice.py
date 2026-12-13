"""The choice of a repository's review: which open findings it asks the owner, at most 5 (the plan
of 2026-12-13, `docs/plans/2026-12-13-periodic-review-one-message.md`, decisions 6 and 7).

It takes the open findings of the kinds `night` and `retro` (`told_plan.TOLD`, the kinds the retro
tells), by the judge's harm, highest first, then the older pass, then the proposal's name in the
order of its day, its kind and its number. A finding of the kind `scan` stays `open` in
`review/findings.json`, and no review asks it yet: the home review of Lem's home folder is to ask
it (decision 4 of that plan), never this one. The
order reads nothing that moves with no new fact, so the same open findings give the same 5, and a
choice that names the findings the current review asks sends nothing (`same`). The 5 is the
owner's number from his interview of 2026-12-13; the order is the session's guess.

A repository holds tens of open findings, not thousands (59 passed in 12 runs in 10 days of Lem's
own repository, the talk of 2026-12-13), so the choice is one sort.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import names, told_plan

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Iterable

    from lem.addons.proposals.review_findings import Finding

# The most questions one review asks the owner (his answer of 2026-12-13).
ASKED = 5

type Order = tuple[int, dt.date, str, str, int]


def order_of(one: Finding) -> Order:
    """Where the finding `one` stands in the choice: its harm, highest first, then the day of its
    pass, then its proposal's day, kind and number."""
    named = names.parsed(one.name)
    if named is None:
        return -one.harm, one.passed_on, one.name, "", 0
    day = named.day.isoformat()
    return -one.harm, one.passed_on, day, named.kind, named.number


def chosen(open_findings: Iterable[Finding]) -> tuple[Finding, ...]:
    """The findings a review asks of `open_findings`: those of the night and the retro, in the
    order of `order_of`, the first `ASKED` of them."""
    asked = (one for one in open_findings if one.kind in told_plan.TOLD)
    return tuple(sorted(asked, key=order_of)[:ASKED])


def same(choice: Iterable[Finding], asked: Iterable[str]) -> bool:
    """Whether the findings of `choice` are those the names `asked` give, in any order."""
    return {one.name for one in choice} == set(asked)
