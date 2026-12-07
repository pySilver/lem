"""The parts under the question of the review's stop in its Inbox message, the decision first
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, criterion 5): one line that says why
the task stopped and names the round, the hold's own line when a refused answer wrote it again
(`model/landing/review_stop.py`), the run's counts ("3 rounds in a row: 11, 9, 2"), and each open
must-fix of the newest round with its place in the code. A newest round that the release before
recorded has its count and no list: its part names the count and the review's file in the task's
folder (`reviews/review-N.md`, or `reviews/landing-K/review-N.md` after a start-over,
`app/landing/review_archive.py`).

No part recommends an answer: the three answers are the owner's alone. A text of the review
agent's stands on one line, so no line of it opens a block of the Inbox.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import stops
from lem.model.landing import review_run, review_stop
from lem.model.owner.verbs import capital
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.model.landing.review_run import Stop
    from lem.records.holds import Blocked
    from lem.records.landing.review import Finding, Reviewed


def under(found: RowFacts) -> tuple[str, ...]:
    """What stands under the stop's question: why it stopped, the run's counts, and the open
    must-fix of its newest round; none for a row that is not the stop's."""
    stopped = stops.review(found)
    if stopped is None:
        return ()
    stop, hold = stopped
    record = found.look.record
    said = lines(record.task.slug, stop, hold)
    return (*said, opened(stop.round, record.landing or Landing()))


def lines(slug: str, stop: Stop, hold: Blocked) -> tuple[str, ...]:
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


def opened(number: int, landing: Landing) -> str:
    """Each open must-fix of round `number`, the newest, with its place, or for a round of the
    release before, which kept no list, its count and its review's file."""
    newest = review_run.rounds(landing)[number - 1]
    if newest.must:
        listed = "\n".join(map(entry, newest.must))
        return f"The open must-fix of round {number}:\n\n{listed}"
    named = file_of(newest, landing)
    left = newest.counts.must_fix
    return (
        f"Round {number} left {left} must-fix, which the release of Lem "
        f"before this one recorded with no place in the code: they are in {named} of the "
        "task's folder, and the answer Merge cannot file them."
    )


def entry(finding: Finding) -> str:
    """One must-fix in a few words: its place in the code, then its title."""
    place = one_line(finding.where).replace("`", "")
    return f"- `{place}` — {one_line(finding.title)}"


def file_of(newest: Reviewed, landing: Landing) -> str:
    """The review's file of `newest` in the task's folder: of this landing, or in the archive
    of the landing it was of."""
    name = f"review-{newest.attempt}.md"
    if any(one is newest for one in landing.reviews):
        return f"reviews/{name}"
    folder = landing_of(newest, landing.archived)
    return f"reviews/landing-{folder}/{name}"


def landing_of(newest: Reviewed, archived: tuple[Reviewed, ...]) -> int:
    """The number of the archive folder of `newest`: the K-th landing whose first attempt the
    archive holds, counted up to `newest`."""
    starts = 0
    for one in archived:
        if one.attempt == 1:
            starts += 1
        if one is newest:
            break
    return starts


def one_line(text: str) -> str:
    """`text` on one line, its spaces and line breaks one space each."""
    return " ".join(text.split())
