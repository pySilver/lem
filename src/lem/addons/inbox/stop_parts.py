"""Under a review stop's question give the cause, round, counts and newest open must-fix with their
places. Keep the hold's words after a refused answer. For an older round with only a count, name
its archived review (`app/landing/review_archive.py`).

List the other reasons the pull request is not green from that round
(`model/landing/stop_list.py`): his Merge approves those too. End with the reviewed commit and
its attached diff against the base, or the reason it is missing. Keep agent text on one line so
it opens no Inbox block. Only the owner chooses, so recommend nothing.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import framed, review_hold, shown
from lem.app.landing import review_files, stop_diff
from lem.model.landing import review_run, review_stop, stop_list
from lem.model.owner.verbs import capital
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.parts import Attached
    from lem.addons.inbox.source import RowFacts
    from lem.records.holds import Blocked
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
    order and in the words of the session's line (`stop_list.said`); none for a round with no
    list, or with no other reason."""
    listed = stop_list.of_round(record.landing or Landing(), number)
    said = stop_list.said(record, listed)
    if not said:
        return ()
    shown_lines = "\n".join(f"- {one}" for one in said)
    return (
        f"The other reasons the pull request is not green at round {number}:\n\n{shown_lines}",
    )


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
