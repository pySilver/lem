"""The first half of `lem proposals tell`, under the records' lock: which entry of the review
thread goes, written whole as `pending` before its send (the plan of 2026-12-13,
`docs/plans/2026-12-13-repository-review-one-message.md`, task 4; the plan of the whole,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decisions 5, 8 and 13).

A tell with a page sends the review that `lem proposals review` chose, as `review/sent.json` holds
it, never a choice made again: it leaves out each finding no longer open and checks the page
(`review_page.py`). A tell with no page sends what is due, as `review_due.due_of` gives it, when
that is a count or a withdrawal, and refuses a due review. Either way the run's told files
(`told_plan.plan_of`) are written only here, in the hold of the lock in which they were planned,
and only for the message that carries them; the entry is written whole as `pending` with its
message, its explainer and its told files, so a send whose reply was lost goes again as it is.

A `pending` review that asks a finding no longer open, after an entry that went, names that entry
(`Prepared.before`): the tell reads the review thread before it sends such a review again, and
records it sent from the Inbox's own message of it, or sets it aside when the Inbox holds none, so
nothing asks a finding the owner decided since it was written (`review_send.found`; the plan of the
picks, `docs/plans/2026-12-13-review-picks-keep-or-drop.md`, decision 6). Any other `pending`
entry goes again as written.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, Final

from lem.addons.proposals import (
    review_carried,
    review_choice,
    review_due,
    review_findings,
    review_message,
    review_page,
    review_sent,
    told_plan,
)
from lem.addons.proposals.review_place import of_repository, pairs_of
from lem.addons.proposals.review_send import Again
from lem.records.base import Frozen

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message

# What is due that a tell with no page sends, each by its kind of entry.
PLAIN: Final[Mapping[str, review_sent.Kind]] = MappingProxyType(
    {
        "count": "count",
        "withdraw": "withdraw",
    }
)


class Prepared(Frozen, frozen=True, kw_only=True):
    """What a tell sends: the `pending` entry, or None when nothing is due; whether it waited
    from a tell before, to go again as it is; each record a verdict still holds back; and, for
    a review that waited and asks a finding no longer open, the newest entry that went before
    it, whose thread the tell reads before it sends that review again, with the findings no
    longer open."""

    entry: review_sent.Entry | None
    again: bool
    held: tuple[told_plan.Held, ...]
    before: Again | None = None


class Page(Frozen, frozen=True, kw_only=True):
    """The explainer page of a review, by its path, and the review's findings with their
    texts, in the order of its questions."""

    explainer: str
    texts: tuple[review_due.Text, ...]


def message_for(
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    carried: review_carried.Carried,
    page: Page | None,
) -> Message:
    """The message of `entry`: a count, a withdrawal, or the review with its page `page`."""
    if page is not None:
        return review_message.review_of(
            entries, entry, page.texts, carried, page.explainer
        )
    if entry.kind == "withdraw":
        return review_message.withdraw_of(entries, entry, carried)
    return review_message.count_of(entries, entry, carried)


def pended(
    state: Path,
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    plan: told_plan.Plan,
    page: Page | None = None,
) -> Prepared:
    """Write the told files of `plan` and the entry `entry` whole as `pending`, with what its
    message carries."""
    carried = review_carried.carried_of(state, plan, entry.asked)
    message = message_for(entries, entry, carried, page)
    told_plan.written(plan)
    written, done = review_sent.pending(
        entries,
        entry,
        message,
        explainer=None if page is None else page.explainer,
        told=tuple(map(str, carried.told)),
    )
    review_sent.write(state, written)
    return Prepared(entry=done, again=False, held=plan.held)


def reviewed(state: Path, entries: review_sent.Entries, explainer: str) -> Prepared:
    """The chosen review, with the page `explainer`, written as `pending`; refused when no
    review is chosen, when a finding of it is no longer open, or when the page does not name
    its findings."""
    entry = entries.chosen
    if entry is None:
        raise review_page.not_chosen()
    found = review_findings.read(state)
    opened = {one.name: one for one in review_findings.open_of(state, found)}
    review_page.kept(state, entries, entry, pairs_of(opened))
    review_page.checked(explainer, entry)
    page = page_of(state, explainer, entry, opened)
    return pended(state, entries, entry, told_plan.plan_of(state, found), page)


def page_of(
    state: Path,
    explainer: str,
    entry: review_sent.Entry,
    opened: Mapping[str, review_findings.Finding],
) -> Page:
    """The page `explainer` of the review `entry`, with the texts of its findings, each open
    in `opened`, in the order of its questions."""
    asked = tuple(opened[name] for name in entry.asked)
    return Page(explainer=explainer, texts=review_due.texts_of(state, asked))


def plain_kind(
    state: Path, entries: review_sent.Entries, found: review_findings.Findings
) -> review_sent.Kind | None:
    """The kind of entry a tell with no page sends, a count or a withdrawal, as
    `review_due.due_of` gives what is due; None when nothing is; refused when a review is due,
    which goes only with its page."""
    choice = review_choice.chosen(review_findings.open_of(state, found))
    counting = bool(review_due.counts_of(state))
    due = review_due.due_of(entries, choice, counting=counting)
    if due == review_sent.REVIEW:
        raise review_page.unexplained(one.name for one in choice)
    return PLAIN.get(due)


def plain(
    state: Path, checkout: Path, entries: review_sent.Entries, today: dt.date
) -> Prepared:
    """The count or the withdrawal that is due, written as `pending` with each chosen review
    set aside; no entry when nothing is due."""
    found = review_findings.read(state)
    kind = plain_kind(state, entries, found)
    plan = told_plan.plan_of(state, found)
    if kind is None:
        return Prepared(entry=None, again=False, held=plan.held)
    left = entries.aside()
    place = of_repository(state, checkout)
    return pended(state, left, review_sent.opened(left, place, kind, today), plan)


def prepared(
    state: Path, checkout: Path, today: dt.date, explainer: str | None
) -> Prepared:
    """What a tell sends, under the records' lock that the caller holds: the `pending` entry
    first, as it is; with a page, the chosen review; with none, a count or a withdrawal."""
    entries = review_sent.read(state)
    waiting = entries.pending
    if waiting is not None and explainer is not None:
        raise review_page.waiting(waiting)
    if waiting is not None:
        opened = pairs_of(one.name for one in review_findings.open_of(state))
        before = before_of(entries, waiting, opened)
        return Prepared(entry=waiting, again=True, held=(), before=before)
    if explainer is not None:
        return reviewed(state, entries, explainer)
    return plain(state, checkout, entries, today)


def before_of(
    entries: review_sent.Entries,
    waiting: review_sent.Entry,
    opened: frozenset[review_sent.Pair],
) -> Again | None:
    """The newest entry of `entries` that went before the `pending` review `waiting`, when that
    review asks a finding whose pair is not in `opened`, with those findings; None for a count,
    a withdrawal, a review whose findings are all open, or one with no entry that went before
    it. The rule of either place, whose caller gives its open findings."""
    if waiting.kind != review_sent.REVIEW:
        return None
    decided = tuple(one.shown for one in waiting.findings if one.pair not in opened)
    if not decided:
        return None
    went = (
        one
        for one in entries.entries
        if one.number < waiting.number and one.message and one.thread
    )
    before = max(went, key=lambda one: one.number, default=None)
    return None if before is None else Again(before=before, decided=decided)
