"""A defect under the bar that Jev reads at the bar or more becomes an item only when the last
line of its run cites a real use, `Real use: RECORD#ENTRY` (`filing_jev.raised`).

Each row ends the run of one defect with no citation, or with a part of one. Two rounds see that
defect word for word, and name an open item that is gone, the second one as another task's item
too, so each of its places has to be seen. Beside it are one defect with a whole citation, whose
two sightings share its one item, one that Jev reads under the bar, and two with no citation that
the second round calls over the bar, which keep their item whatever Jev says. Another defect of the
first one's title is over the bar and held by another open task's item at the first one's path,
which gives the first one no item. The scores are fixed, and nothing is sent."""

import pytest
from msgspec.structs import replace

from lem.app.landing import pr_outside
from lem.model.landing import alike, filing, filing_jev, filing_place, propose_jev
from lem.model.landing.elsewhere import Elsewhere
from lem.model.landing.filing_flags import Flags
from lem.model.landing.items import BacklogItem
from lem.records.landing.review import Finding, JevRead
from unit.landing.worlds import MOMENT, PREPARED, REVIEWED, task, world

RECORD = "task/a-late-inbox-answer-delivers-its-note-once"
CITATION = f"Real use: {RECORD}#decision-4"
REASON = "no record of real use cited"
RUN = "A decision with two expert answers and one adviser says it was taken by one expert."
# The open item the review named, which left the backlog before `file` ran, at the very path that
# an item planned for the defect takes.
GONE = "docs/backlog/a-decision-counts-one-expert-of-two.md"
UNCITED = Finding(
    id="r1.1",
    level="nit",
    where="src/app/decisions.py:said",
    title="a decision counts one expert of two",
    what=RUN,
    against="under",
    why="the decision itself is right",
    open=GONE,
)
CITED = replace(
    UNCITED,
    id="r1.2",
    title="a commit message counts one expert of two",
    what=f"{RUN}\n\n{CITATION}",
    open="docs/backlog/a-commit-message-counts-one-expert-of-two.md",
)
CITED_AGAIN = replace(CITED, id="r2.3")
LOW = replace(UNCITED, id="r1.3", title="a worker has another name", open=None)
# One defect with no citation that round 1 calls under the bar and round 2 over it.
UNDER = replace(UNCITED, id="r1.4", title="a report leaves out a decision", open=None)
OVER = replace(UNDER, id="r2.2", against="over", why="a decision is lost")
# Another such defect, which Jev reads under the bar, and whose over call names an item that left at
# the path its own title gives.
UNDER_LOW = replace(UNDER, id="r1.5", title="a report names a decision twice")
OVER_LOW = replace(
    UNDER_LOW,
    id="r2.6",
    against="over",
    why="a decision is counted twice",
    open="docs/backlog/a-report-names-a-decision-twice.md",
)
# Another defect of the first one's title, over the bar, which another open task's item holds at the
# path that the first one's item is planned at.
OTHER = Elsewhere(
    task="other-task",
    entry=BacklogItem(path=GONE, title=UNCITED.title, worth="later"),
    text="",
)
HELD = replace(
    UNCITED, id="r2.5", what="A vote is counted twice.", against="over", open=OTHER.key
)


def key(finding: Finding) -> str:
    """The key Jev's read of `finding` is kept by."""
    return alike.key_of(filing_place.defect_of(finding))


@pytest.mark.parametrize(
    ("last", "score"),
    [
        pytest.param("The board shows it too.", 0.93, id="no-line"),
        pytest.param("The board shows it too.", propose_jev.OVER_AT, id="at-the-bar"),
        pytest.param("Real use: #decision-4", 0.93, id="no-record"),
        pytest.param(f"Real use: {RECORD}", 0.93, id="no-mark"),
        pytest.param(f"Real use: {RECORD}#", 0.93, id="no-entry"),
        pytest.param(f"{CITATION} of it", 0.93, id="a-space-in-the-entry"),
        pytest.param("Real use: the task#decision-4", 0.93, id="a-space-in-the-record"),
        pytest.param(f"{CITATION}#2", 0.93, id="a-second-mark"),
        pytest.param(f"{CITATION}\n\nThe board shows it.", 0.93, id="not-last"),
    ],
)
def test_a_defect_with_no_whole_citation_is_seen_with_the_reason_and_gets_no_item(
    last: str, score: float
) -> None:
    uncited = replace(UNCITED, what=f"{RUN}\n\n{last}")
    again = replace(uncited, id="r2.1")
    keyed = replace(uncited, id="r2.4", open=f"a-landed-task:{GONE}")
    first = replace(
        REVIEWED,
        findings=(uncited, CITED, LOW, UNDER, UNDER_LOW),
        to_file=("r1.1", "r1.2", "r1.3", "r1.4", "r1.5"),
    )
    second = replace(
        REVIEWED,
        attempt=2,
        findings=(again, OVER, CITED_AGAIN, keyed, HELD, OVER_LOW),
        to_file=("r2.1", "r2.2", "r2.3", "r2.4", "r2.5", "r2.6"),
    )
    record = task(**{**PREPARED, "reviews": (first, second), "filed": ()})
    shelf = filing_place.Shelf(folder="docs/backlog", elsewhere=(OTHER,))
    planned = filing.decide(record, world(), shelf, Flags())
    assert isinstance(planned, filing.Placed), planned

    scores = {
        key(uncited): score,
        key(CITED): 0.92,
        key(LOW): 0.32,
        key(UNDER): score,
        key(UNDER_LOW): 0.32,
    }
    reads = {
        one: JevRead(key=one, score=said, at=MOMENT) for one, said in scores.items()
    }
    placed = filing_jev.raised(planned, filing_jev.under(planned), reads)

    assert [(one.defect.title, one.written.worth) for one in placed.writes] == [
        (CITED.title, "later"),
        (OVER.title, "later"),
        (OVER_LOW.title, "later"),
    ]
    assert CITATION in placed.writes[0].text.splitlines()
    places = {one.finding: one for one in placed.filed}
    for one, other in ((CITED, CITED_AGAIN), (UNDER, OVER), (UNDER_LOW, OVER_LOW)):
        for number in (one.id, other.id):
            place = places[number]
            assert (place.disposition, place.worth) == ("item", "later")
        assert places[one.id].path == places[other.id].path
    held = places[HELD.id]
    assert (held.disposition, held.task, held.path) == ("same", OTHER.task, GONE)
    for found in (uncited, again, keyed):
        place = places[found.id]
        assert (place.disposition, place.path) == ("seen", None)
        assert place.jev is not None and place.jev.score == score
        line = pr_outside.worded(found, place)
        for said in (found.where, found.title, UNCITED.why or ""):
            assert said in line
        assert line.endswith(f"{REASON}; Jev: {score:.2f}")
        assert GONE not in line
    low = pr_outside.worded(LOW, places["r1.3"])
    assert low.endswith("; Jev: 0.32")
    assert REASON not in low
