"""The parts under the question of the review's stop in its Inbox message, the decision first
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, criterion 5): one line that says why
the task stopped and names the round, the hold's own line when a refused answer wrote it again
(`model/landing/review_stop.py`), the run's counts ("3 rounds in a row: 11, 9, 2"), and each open
must-fix of the newest round with its place in the code. A newest round that the release before
recorded has its count and no list: its part names the count and the review's file in the task's
folder (`reviews/review-N.md`, or `reviews/landing-K/review-N.md` after a start-over,
`app/landing/review_archive.py`).

Under the open must-fix, each other reason the pull request is not green on the list the stop's
round wrote (`model/landing/stop_list.py`), which the answer Merge approves with the must-fix
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 3): a decision of Lem's as
"decision N, taken by WHO: PICK", every other reason in its own words. A round with no list
(one a build before the list recorded) has no such part. Last, the commit the round reviewed and
the line of its diff against the base, attached from the task's folder
(`app/landing/stop_diff.py`), or its `Missing:` line with why, which the line of a refused
attachment replaces too (`refused.without`).

No part recommends an answer: the three answers are the owner's alone. A text of an agent (the
review's, a decision's pick) stands on one line, so no line of it opens a block of the Inbox.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import framed, review_hold, shown
from lem.app.landing import review_files, stop_diff
from lem.model.landing import green_words, review_run, review_stop, stop_list
from lem.model.owner.verbs import capital
from lem.records.decisions import Taken
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.parts import Attached
    from lem.addons.inbox.source import RowFacts
    from lem.records.holds import Blocked
    from lem.records.landing.record import Listed
    from lem.records.landing.review import Finding
    from lem.records.record import Record


def report(folder: Path, found: RowFacts) -> str | None:
    """The report path for a stop whose record gives only a must-fix count."""
    stopped = review_hold.review(found)
    if stopped is None:
        return None
    record = found.look.record
    number = stopped[0].round
    review = review_run.rounds(record.landing or Landing())[number - 1]
    if review.must:
        return None
    path = review_files.report(folder, record, number)
    return None if path is None else path.as_posix()


def diff(folder: Path, found: RowFacts) -> Attached | None:
    """The diff of the commit the stop's round reviewed, as the Inbox checks an attachment in
    the task's folder `folder` (`stop_diff.py`); None for a row that is not the stop's."""
    if review_hold.review(found) is None:
        return None
    answered = stop_diff.answered(found.look.record)
    if answered is None:
        return None
    return shown.attached(folder, stop_diff.WHAT, stop_diff.relative(answered.round))


def under(
    found: RowFacts, report: str | None, attached: Attached | None = None
) -> tuple[str, ...]:
    """What stands under the stop's question: why it stopped, the run's counts, the open
    must-fix of its newest round, each other reason on its round's list, and the commit it
    reviewed with the line of its diff `attached`; none for a row that is not the stop's."""
    stopped = review_hold.review(found)
    if stopped is None:
        return ()
    stop, hold = stopped
    record = found.look.record
    said = lines(record.task.slug, stop, hold)
    return (
        *said,
        opened(stop.round, record.landing or Landing(), report),
        *others(record, stop.round),
        *change(record, attached),
    )


def lines(slug: str, stop: review_run.Stop, hold: Blocked) -> tuple[str, ...]:
    """The line of why the task stopped, the hold's own line when it says more than the hold
    the stop puts (a refused answer's words), and the run's counts."""
    said = (
        f"The review stopped the task at round {stop.round}: its rounds keep leaving a "
        "must-fix, and no builder or review round runs before the owner answers."
    )
    run = ", ".join(map(str, stop.counts))
    counted = f"{len(stop.counts)} rounds in a row: {run}"
    standard = review_stop.hold_of(slug, stop, hold.since)
    if hold.why == standard.why:
        return (said, counted)
    return (said, one_line(capital(hold.why)), counted)


def opened(number: int, landing: Landing, report: str | None) -> str:
    """Each open must-fix of round `number`, the newest, with its place, or for a round of the
    release before, which kept no list, its count and its review's file."""
    newest = review_run.rounds(landing)[number - 1]
    if newest.must:
        listed = "\n".join(map(entry, newest.must))
        return f"The open must-fix of round {number}:\n\n{listed}"
    left = newest.counts.must_fix
    where = (
        "Lem could not identify the review report."
        if report is None
        else f"Find them in {report} of the task's folder."
    )
    return (
        f"Round {number} left {left} must-fix, which the release of Lem "
        f"before this one recorded with no place in the code. {where} "
        "The answer Merge cannot file them."
    )


def others(record: Record, number: int) -> tuple[str, ...]:
    """The part of each reason but the must-fix on the list of round `number`, in the list's
    order; none for a round with no list, or with no other reason."""
    listed = stop_list.of_round(record.landing or Landing(), number)
    reasons = () if listed is None else listed.reasons
    said = tuple(filter(None, (reason_of(record, one) for one in reasons)))
    if not said:
        return ()
    shown_lines = "\n".join(f"- {one}" for one in said)
    return (
        f"The other reasons the pull request is not green at round {number}:\n\n{shown_lines}",
    )


def reason_of(record: Record, listed: Listed) -> str | None:
    """One reason of the list on one line: a decision of Lem's as "decision N, taken by WHO:
    PICK", any other in its own words; None for the must-fix, which its own part gives, and
    for a key whose words another reason says."""
    key = listed.key
    if key.kind == "must-fix" or listed.text is None:
        return None
    decision = decided(record, key.subject) if key.kind == "decision" else None
    if decision is None:
        return one_line(listed.text)
    taken = green_words.taken_by(decision)
    return f"decision {decision.id}, taken by {taken}: {one_line(decision.chose)}"


def decided(record: Record, subject: str | None) -> Taken | None:
    """The decision of the record whose id a reason's key names as its subject."""
    found = (
        one
        for one in record.task.decisions
        if isinstance(one, Taken) and str(one.id) == subject
    )
    return next(found, None)


def change(record: Record, attached: Attached | None) -> tuple[str, ...]:
    """The commit the stop's round reviewed, and the line of its diff `attached`: the file,
    or why it is missing; none without the diff's part."""
    answered = stop_diff.answered(record)
    if attached is None or answered is None:
        return ()
    commit = f"Round {answered.round} reviewed commit {answered.tip}: the change the owner answers."
    return (f"{commit}\n{framed.named(attached)}",)


def entry(finding: Finding) -> str:
    """One must-fix in a few words: its place in the code, then its title."""
    place = one_line(finding.where).replace("`", "")
    return f"- `{place}` — {one_line(finding.title)}"


def one_line(text: str) -> str:
    """`text` on one line, its spaces and line breaks one space each."""
    return " ".join(text.split())
