"""`lem proposals review`: what the repository's review owes the owner's Inbox now.

His picks are read first (`review_picks.taken`), so a new review leaves out the findings he
decided. With no Inbox, the choice comes from the records alone. A later refusal leaves the saved
picks for the next read.

A pending message is due again before any change. A current review with no open finding is due
for a withdrawal. Otherwise a new or changed choice is saved as `chosen` under the records' lock,
and an unsent choice that no longer holds is set aside. With no change, only a retro's count that
has all its verdicts and no told file yet is due. Otherwise nothing is due.
"""

from typing import TYPE_CHECKING, Literal

import msgspec

from lem.addons.proposals import (
    days,
    names,
    review_choice,
    review_findings,
    review_picks,
    review_sent,
    told_plan,
    told_sends,
)
from lem.addons.proposals.review_again import came_back_of
from lem.addons.proposals.review_answers import Answers, answers_of
from lem.addons.proposals.review_place import Place, of_repository, pairs_of
from lem.records.base import Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Iterable
    from pathlib import Path

    from lem.addons.proposals.record import DayRecord, Kind, Proposal
    from lem.ports.plannotator import Inbox

type Due = Literal["pending", "review", "withdraw", "count", "nothing"]


class Text(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One chosen finding with its text: its proposal's name, the judge's harm and line of why,
    the proposal's area, move, body, source and place, and the line that says it came back
    after the work from a finding the owner kept landed (`review_again.py`), null when it did
    not come back."""

    name: str
    harm: int
    why: str
    area: str
    move: str
    body: str
    source: str
    where: str
    came_back: str | None = None


class Reviewed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What is due: its word; the entry it is about (the `pending` one, or the `chosen` review);
    the current review, which a new review replaces and a withdrawal ends; each chosen finding
    with its text; each retro record whose count of builder decisions waits, `retro of DAY`;
    and each pick of the owner that the read before the choice saved, and each of his answers
    it saved as not taken, with why."""

    due: Due
    entry: review_sent.Entry | None
    current: review_sent.Entry | None
    findings: tuple[Text, ...]
    counts: tuple[str, ...]
    picks: tuple[review_picks.Took, ...] = ()
    not_taken: tuple[review_picks.NotTaken, ...] = ()
    # Each saved answer of the current review, whoever saved it (the board's look too), which
    # the session that waits for the owner's reply says in the review's thread.
    answers: Answers = msgspec.field(default_factory=Answers)


def due_of(
    entries: review_sent.Entries,
    choice: tuple[review_findings.Finding, ...],
    *,
    counting: bool,
) -> Due:
    """What is due of the review thread `entries`, the choice `choice` of a repository's
    review, whose findings are known by their proposals' names alone, and whether a retro's
    count waits (`counting`)."""
    asked = pairs_of(one.name for one in choice)
    return due_by(entries, asked, counting=counting)


def due_by(
    entries: review_sent.Entries,
    asked: frozenset[review_sent.Pair],
    *,
    counting: bool,
) -> Due:
    """What is due of the review thread `entries` of either place, the choice whose findings
    are the pairs `asked`, and whether a retro's count waits (`counting`): the choice is the
    current review's when it asks the same pairs, in any order, so it sends nothing."""
    if entries.pending is not None:
        return "pending"
    current = entries.current
    if not asked and current is not None:
        return "withdraw"
    asks = None if current is None else {one.pair for one in current.findings}
    if asked and asked != asks:
        return review_sent.REVIEW
    return "count" if counting else "nothing"


def counting(record: DayRecord, sends: list[told_sends.Send]) -> bool:
    """Whether the retro record's count of builder decisions waits: a run of it carries one
    that no told file `sends` of it carries yet (`told_plan.counted_of`), and no proposal of it
    waits for a verdict, so the tell can write the told file that carries the count."""
    told = told_sends.told_numbers(sends)
    if told_plan.held_of(record, told) is not None:
        return False
    return told_plan.counted_of(record, sends) is not None


def counts_of(state: Path) -> tuple[str, ...]:
    """Each retro record of the state folder whose count of builder decisions waits
    (`counting`), as `retro of DAY`. A record whose proposal waits for a verdict gives no told
    file, so its count waits with it for the judge and goes with the message of a later retro,
    never in a message that carries no told file of its run."""
    sends = told_sends.sends_of(state)
    return tuple(
        f"retro of {record.date}"
        for _, _, record in days.every(state, ("retro",))
        if counting(record, sends[record.kind, record.date])
    )


def texts_of(
    state: Path,
    choice: tuple[review_findings.Finding, ...],
    kinds: Iterable[Kind] = told_plan.TOLD,
) -> tuple[Text, ...]:
    """Each finding of `choice` with its proposal's text, from its day record of the `kinds`,
    by default the night's and the retro's, and the line of each that came back."""
    proposals = {
        names.name_of(kind, record.date, one.number): one
        for kind, _, record in days.every(state, kinds)
        for one in record.proposals
    }
    came = came_back_of(state, choice)
    return tuple(
        text_of(one, proposals[one.name], came.get(one.name)) for one in choice
    )


def text_of(
    finding: review_findings.Finding, proposal: Proposal, came_back: str | None = None
) -> Text:
    """The finding `finding` with the text of its proposal `proposal`, and the line
    `came_back` when it came back."""
    return Text(
        name=finding.name,
        harm=finding.harm,
        why=finding.why,
        area=proposal.area,
        move=proposal.move,
        body=proposal.body,
        source=proposal.source,
        where=proposal.where,
        came_back=came_back,
    )


def picks_of(state: Path, inbox: Inbox | None, today: dt.date) -> review_picks.Taken:
    """The owner's picks of the state folder `state` that a read through `inbox` saved on
    `today`; none with no Inbox, or with one that does not run while the read would call it."""
    if inbox is None:
        return review_picks.Taken()
    if review_picks.reads(state) and not inbox.status().running:
        return review_picks.Taken()
    return review_picks.taken(inbox, state, today)


def reviewed(
    state: Path, checkout: Path, today: dt.date, *, inbox: Inbox | None = None
) -> Reviewed:
    """What the review of the repository `checkout` owes the owner's Inbox on `today`, after
    the owner's picks read through `inbox`; a review that is due written as `chosen`, and a
    `chosen` one no longer due set aside."""
    taken = picks_of(state, inbox, today)
    with reviewer_items.held(state):
        found = chosen_of(state, checkout, today)
        answers = answers_of(state, found.current)
    return msgspec.structs.replace(
        found, picks=taken.picks, not_taken=taken.not_taken, answers=answers
    )


def chosen_of(state: Path, checkout: Path, today: dt.date) -> Reviewed:
    """What is due of the review of `checkout` on `today`, under the records' lock that the
    caller holds, written as `reviewed` says."""
    entries = review_sent.read(state)
    choice = review_choice.chosen(review_findings.open_of(state))
    counts = counts_of(state)
    due = due_of(entries, choice, counting=bool(counts))
    entry = settled(
        of_repository(state, checkout),
        entries,
        today,
        asked_of(choice) if due == review_sent.REVIEW else None,
    )
    return Reviewed(
        due=due,
        entry=entry,
        current=entries.current,
        findings=texts_of(state, choice) if due == review_sent.REVIEW else (),
        counts=counts,
    )


def asked_of(
    choice: tuple[review_findings.Finding, ...],
) -> tuple[review_sent.Asking, ...]:
    """The questions of a repository's review on the findings of `choice`, each by its
    proposal's name alone: the repository's review holds one checkout."""
    return tuple(review_sent.Asking(finding=one.name) for one in choice)


def settled(
    place: Place,
    entries: review_sent.Entries,
    today: dt.date,
    asked: tuple[review_sent.Asking, ...] | None,
) -> review_sent.Entry | None:
    """Write the review thread of the place `place` after the choice, and give the entry the
    due word is about: the `chosen` review that asks the findings of `asked` on `today` when a
    review is due, else the `pending` entry, or none, with each `chosen` review set aside."""
    if asked is None:
        written, entry = entries.aside(), entries.pending
    else:
        written, entry = review_sent.chosen(entries, place, asked, today)
    if written != entries:
        review_sent.write(place.folder, written)
    return entry
