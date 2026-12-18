"""Prepare one whole pending entry under the home lock for `lem scan tell`. Use the repository
review's rules (`addons/proposals/review_written.py`), with no count. Retry pending work first
and refuse a page while it waits.

Check the page against the saved choice by label after leaving out closed findings. Without a
page only a withdrawal can go. Read the checkouts without their locks and write told files only
for this message (`home_carried.py`). Give a pending review with a closed finding its
predecessor so `review_send.found` checks the thread first.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import review_due, review_page, review_sent, review_written
from lem.addons.proposals.review_place import HOME, of_home
from lem.addons.proposals.review_send import Again
from lem.addons.scan import claims, home_carried, home_choice, home_findings
from lem.records.base import Frozen

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.records.scan_runs import Run


class Prepared(Frozen, frozen=True, kw_only=True):
    """What a tell sends: the `pending` entry, or None when nothing is due; whether it waited
    from a tell before, to go again as it is; and, for a review that waited and asks a finding
    no longer open, the newest entry that went before it, with the findings no longer open."""

    entry: review_sent.Entry | None
    again: bool
    before: Again | None = None


def opened_of(home: Path) -> dict[review_sent.Pair, home_findings.Open]:
    """The open findings of the scan in the checkouts of the list of `home` that read, by the
    pairs of their checkouts and their names."""
    found = home_findings.found_of(home).findings
    return {one.pair: one for one in found}


def pended(
    home: Path,
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    runs: tuple[Run, ...],
    page: review_written.Page | None = None,
) -> Prepared:
    """Write the told files the message of `entry` carries and the entry whole as `pending`,
    with what its message carries; `runs` the scan's runs with no receipt."""
    folder = claims.folder_of(home)
    carried = home_carried.carried_of(folder, runs, entry)
    message = review_written.message_for(entries, entry, carried, page)
    home_carried.written(folder, runs)
    written, done = review_sent.pending(
        entries,
        entry,
        message,
        explainer=None if page is None else page.explainer,
        told=carried.attached,
    )
    review_sent.write(home, written)
    return Prepared(entry=done, again=False)


def reviewed(
    home: Path,
    entries: review_sent.Entries,
    runs: tuple[Run, ...],
    explainer: str,
) -> Prepared:
    """The chosen review, with the page `explainer`, written as `pending`; refused when no
    review is chosen, when a finding of it is no longer open, or when the page does not name
    each finding by its label."""
    entry = entries.chosen
    if entry is None:
        raise review_page.not_chosen(HOME)
    opened = opened_of(home)
    review_page.kept(home, entries, entry, opened)
    review_page.checked(explainer, entry)
    chosen = (opened[one.pair] for one in entry.findings)
    texts = tuple(home_findings.text_of(one) for one in chosen)
    page = review_written.Page(explainer=explainer, texts=texts)
    return pended(home, entries, entry, runs, page)


def plain(
    home: Path, entries: review_sent.Entries, runs: tuple[Run, ...], today: dt.date
) -> Prepared:
    """The withdrawal when it is due, written as `pending` with each chosen review set aside;
    no entry when nothing is due; refused when a review is due, which goes only with its
    page."""
    choice = home_choice.chosen(home_findings.found_of(home).findings)
    due = review_due.due_by(entries, home_choice.pairs_of(choice), counting=False)
    if due == review_sent.REVIEW:
        raise review_page.unexplained((one.label for one in choice), HOME)
    if due != "withdraw":
        return Prepared(entry=None, again=False)
    left = entries.aside()
    entry = review_sent.opened(left, of_home(home), "withdraw", today)
    return pended(home, left, entry, runs)


def prepared(
    home: Path,
    runs: tuple[Run, ...],
    today: dt.date,
    explainer: str | None,
) -> Prepared:
    """What a tell of the scan's review in Lem's home folder `home` sends, under the lock of
    that folder that the caller holds, `runs` the scan's runs with no receipt: the `pending`
    entry first, as it is; with a page, the chosen review; with none, the withdrawal."""
    entries = review_sent.read(home)
    waiting = entries.pending
    if waiting is not None and explainer is not None:
        raise review_page.waiting(waiting)
    if waiting is not None:
        opened = frozenset(opened_of(home))
        before = review_written.before_of(entries, waiting, opened)
        return Prepared(entry=waiting, again=True, before=before)
    if explainer is not None:
        return reviewed(home, entries, runs, explainer)
    return plain(home, entries, runs, today)
