"""The choice of the scan's review in Lem's home folder: which open findings of the scan it asks
the owner, at most 5, across the repositories of the machine's list
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 2; decision 4 of the plan of the whole,
`docs/plans/2026-12-13-periodic-review-one-message.md`).

The order is the repository's review's (`review_choice.order_of`: the judge's harm, highest first,
then the older pass), with the repository's name before the proposal's name, so shop's and blog's
"scan of 2026-12-14 #1" of one harm and one day stand in the order of their repositories' names.
It reads nothing that moves with no new fact, so the same open findings give the same 5. Each
question binds the pair of its finding's checkout and its proposal's name
(`review_sent.Asking.checkout`), and the choice compares with the current review by those pairs
(`review_due.due_by`), never by the name alone.

A Mac holds a handful of repositories, each with tens of open findings at most (59 passed in 12
runs in 10 days of Lem's own repository, the talk of 2026-12-13), so the choice is one sort.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import review_choice, review_sent

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Iterable

    from lem.addons.scan.home_findings import Open

type Order = tuple[int, dt.date, str, review_choice.Order]


def order_of(one: Open) -> Order:
    """Where the finding `one` stands in the choice: its harm, highest first, then the day of its
    pass, then its repository's name, then its proposal's day, kind and number, as the
    repository's review orders them (`review_choice.order_of`)."""
    found = one.finding
    return -found.harm, found.passed_on, one.repository, review_choice.order_of(found)


def chosen(opened: Iterable[Open]) -> tuple[Open, ...]:
    """The findings the scan's review asks of `opened`, in the order of `order_of`, the first
    `review_choice.ASKED` of them."""
    return tuple(sorted(opened, key=order_of)[: review_choice.ASKED])


def asked_of(choice: Iterable[Open]) -> tuple[review_sent.Asking, ...]:
    """The questions of the scan's review on the findings of `choice`, each by its checkout's
    path and its proposal's name, with the label its page and its prompt name it by."""
    return tuple(
        review_sent.Asking(
            finding=one.finding.name, checkout=one.checkout, label=one.label
        )
        for one in choice
    )


def pairs_of(choice: Iterable[Open]) -> frozenset[review_sent.Pair]:
    """The findings of `choice` as the pairs the review's questions compare by."""
    return frozenset((one.checkout, one.finding.name) for one in choice)
