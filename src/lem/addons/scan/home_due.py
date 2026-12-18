"""`lem scan review`: what the scan's review in Lem's home folder owes the owner's Inbox now, the
first of the scan's two commands after its reviewers
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 2; decisions 4, 5 and 9; decision 7 of
the plan of the whole, `docs/plans/2026-12-13-periodic-review-one-message.md`).

Only the session that holds the scan's claim runs it (`claims.held_by`); it takes no claim and ends
none. First it reads the owner's picks of the home thread (`scan/picks.picks_of`), so its choice
never asks a finding he decided by then, and an answer that waited for its checkout is written
first. Then it takes the open findings of the kind `scan` of each checkout of the machine's list
(`home_findings.py`), chooses at most 5 (`home_choice.py`), and gives what is due by the rule of a
repository's review (`review_due.due_by`), in this order:

- `pending`: an entry of `review/sent.json` written whole and not sent yet goes again as it is;
- `withdraw`: no scan finding of the list is open and a home review is current;
- `review`: the choice is not the findings the current review asks, by their pairs, or no review
  is current; it is written as `chosen` (`review_due.settled`), and given with its texts;
- `nothing`: none of these. The home review has no count (decision 5): a scan has no builder
  decisions to count.

Its writes are those of `review_due.settled`, into `review/sent.json` of Lem's home folder, beside
the scan's folder and never in it (decision 9), under the lock of that folder
(`reviewer_items.held`). While it chooses it takes no repository's lock: it only reads their
records. The read of his picks before it holds the home lock, then a repository's inside it, the
one order of the two (decision 3).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import review_answers, review_due, review_picks, review_sent
from lem.addons.proposals.review_place import of_home
from lem.addons.scan import claims, home_choice, home_findings, picks
from lem.records.base import Frozen
from lem.records.scan_reads import Unread
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.ports.plannotator import Inbox


class Text(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One chosen finding of the scan with its text: its label, `NAME in REPOSITORY`, which the
    page and the question name it by; its proposal's name; the list's name of its repository and
    its checkout's path; the judge's harm and line of why; the proposal's area, move, body,
    source and place; and the line that says it came back after the work from a finding the
    owner kept landed, null when it did not come back."""

    label: str
    name: str
    repository: str
    checkout: str
    harm: int
    why: str
    area: str
    move: str
    body: str
    source: str
    where: str
    came_back: str | None = None


class Reviewed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What is due of the scan's review: its word; the entry it is about (the `pending` one, or
    the `chosen` review, with its number), null with none; the current review, which a new
    review replaces and a withdrawal ends; each chosen finding with its text, in the order of
    its questions; each checkout of the list that did not read, with why; and each pick of the
    owner that the read before the choice saved, and each of his answers it saved as not taken
    or waiting, with why."""

    due: review_due.Due
    entry: review_sent.Entry | None
    current: review_sent.Entry | None
    findings: tuple[Text, ...]
    unread: tuple[Unread, ...]
    picks: tuple[review_picks.Took, ...] = ()
    not_taken: tuple[review_picks.NotTaken, ...] = ()
    # Each saved answer of the current review, whoever saved it (the board's look too), which
    # the session that waits for the owner's reply says in the review's thread.
    answers: review_answers.Answers = msgspec.field(
        default_factory=review_answers.Answers
    )


def text_of(one: home_findings.Open) -> Text:
    """The chosen finding `one` with the text of its proposal, read from its repository's day
    record of the scan."""
    return Text(
        label=one.label,
        repository=one.repository,
        checkout=one.checkout,
        **msgspec.structs.asdict(home_findings.text_of(one)),
    )


def chosen_of(home: Path, today: dt.date) -> Reviewed:
    """What is due of the scan's review of Lem's home folder `home` on `today`, under the lock
    of that folder that the caller holds; a review that is due written as `chosen`, and a
    `chosen` one no longer due set aside."""
    entries = review_sent.read(home)
    found = home_findings.found_of(home)
    choice = home_choice.chosen(found.findings)
    due = review_due.due_by(entries, home_choice.pairs_of(choice), counting=False)
    asked = home_choice.asked_of(choice) if due == review_sent.REVIEW else None
    return Reviewed(
        due=due,
        entry=review_due.settled(of_home(home), entries, today, asked),
        current=entries.current,
        findings=() if asked is None else tuple(text_of(one) for one in choice),
        unread=found.unread,
    )


def reviewed(
    home: Path, caller: str | None, today: dt.date, *, inbox: Inbox | None = None
) -> Reviewed:
    """What the scan's review of Lem's home folder `home` owes the owner's Inbox on `today`,
    after the owner's picks read through `inbox`; refused unless the session `caller` holds the
    scan's claim."""
    claims.held_by(claims.folder_of(home), caller)
    taken = picks.picks_of(home, inbox, today)
    with reviewer_items.held(home):
        found = chosen_of(home, today)
        answers = review_answers.answers_of(home, found.current)
    return msgspec.structs.replace(
        found, picks=taken.picks, not_taken=taken.not_taken, answers=answers
    )
