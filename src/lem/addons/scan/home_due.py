"""`lem scan review`: what the home thread owes the owner's Inbox now. Only the session with the
claim may run it. The waiting answers are written and his picks read first, so a decided finding
stays out.

It chooses at most five open scan findings of the listed checkouts (`home_choice.py`). A pending
message is due again first, and a current review is due for a withdrawal when none is open. A
changed choice is saved by checkout and name; else nothing is due. A scan has no builder
decisions to count.

It writes `review/sent.json` under the home lock, outside the scan folder. The choice reads the
repositories without their locks. A pick takes the home lock before the checkout's.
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
    """What the scan owes, the entry and current review, the chosen texts in question order, unread
    checkouts and saved answers. Keep why a checkout failed or an answer waits so the agent can
    account for each omission.
    """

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
