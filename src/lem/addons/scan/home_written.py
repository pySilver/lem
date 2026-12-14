"""The first half of `lem scan tell`, under the lock of Lem's home folder: which entry of the scan's
review goes, written whole as `pending` before its send
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 3; decisions 1, 5 and 7).

It takes the order of a repository's tell (`addons/proposals/review_written.py`) and calls the
modules that hold its rules, with Lem's home folder as the place (`review_place.of_home`): an entry
that waits as `pending` goes first, as it is, and a page is refused while one waits
(`review_page.waiting`); with a page, the review that `lem scan review` chose, as
`review/sent.json` holds it, each finding no longer open left out and the page checked against
each label (`review_page.kept`, `checked`); with no page, the withdrawal when no scan finding of
the list is open and a review is current, and nothing else, as `review_due.due_by` gives what is
due with no count (decision 5), a due review refused (`review_page.unexplained`). A `pending`
review that asks a finding no longer open names the newest entry that went before it
(`review_written.before_of`), so the send reads the thread first (`review_send.found`). The open
findings are those of the checkouts of the list that read (`home_findings.py`), by their pairs.

The message is made by `review_message.py`, and it carries the told files of the scan's runs that
may go and of the findings it asks (`home_carried.py`), written only here, for it. It takes no
repository's lock: it only reads their records.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import review_due, review_page, review_sent, review_written
from lem.addons.proposals.review_place import HOME, of_home
from lem.addons.proposals.review_send import Again
from lem.addons.scan import claims, home_carried, home_choice, home_findings, reading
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
    return {(one.checkout, one.finding.name): one for one in found}


def text_of(one: home_findings.Open) -> review_due.Text:
    """The open finding `one` with the text of its proposal, from its repository's day record
    of the scan."""
    return review_due.texts_of(one.state, (one.finding,), (reading.KIND,))[0]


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
    texts = tuple(text_of(opened[one.pair]) for one in entry.findings)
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
