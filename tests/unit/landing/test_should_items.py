"""A should of the change over the bar, as the review's record lists it under `should_items`:
`read --record` keeps it as a finding to file (`model/landing/review.py`, `review_outside.py`),
`file` gives it an item `worth: later` (`model/landing/filing.py`, `filing_place.py`), and the
pull request names its item and never lists it as seen outside the change
(`app/landing/pr_words.py`, `pr_outside.py`). An answer of the release before still decodes.
After the reviewer supplies its `must` list, it files without `should_items` as before."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import pr_outside, pr_words
from lem.model.landing import filing, filing_place, review, review_due
from lem.model.landing.filing_flags import Flags
from lem.model.landing.review_said import Outside, Said
from lem.records.landing.record import Landing
from lem.records.landing.review import Filed, Finding, Reviewed
from unit.landing.worlds import MOMENT, PREPARED, TIP, task, world

if TYPE_CHECKING:
    from lem.records.record import Record

FACTS = review_due.Facts()
DEFECT = Outside(
    where="a.py:f",
    title="f drops a line",
    what="f(2) gives 1",
    against="under",
    why="a reader of the code meets it",
)
SHOULD = Outside(
    where="note.py:write",
    title="a note over 10000 characters loses its end",
    what="lem task note t --text with 50000 characters keeps the first 10000",
    against="over",
)
# The release before names the outside defect and writes neither `must` nor `should_items`.
OLD = {
    "attempt": 1,
    "tip": TIP,
    "kind": "read",
    "answered": ["claude"],
    "bar": [],
    "careful": False,
    "careful_why": "it reaches no topic",
    "should": 1,
    "outside": [
        {
            "where": DEFECT.where,
            "title": DEFECT.title,
            "what": DEFECT.what,
            "bar": DEFECT.against,
            "why": DEFECT.why,
        }
    ],
}


def fresh() -> Record:
    """A fast-track task whose checks passed on `TIP`, with no review yet."""
    return task(**{**PREPARED, "reviews": (), "filed": ()})


def reviewed(said: Said) -> Reviewed:
    """The review `read --record` keeps of `said`; a case fails on a refusal."""
    found = review.decide(fresh(), world(), said, FACTS)
    assert isinstance(found, Reviewed), found
    return found


def decoded(body: dict) -> Said:
    """The record from its JSON, as `read --record` reads the file."""
    return msgspec.json.decode(msgspec.json.encode(body), type=Said)


def with_should() -> Said:
    """The record of `OLD` with one should over the bar beside its defect."""
    return replace(decoded({**OLD, "must": []}), should_items=(SHOULD,))


def test_a_should_over_the_bar_is_a_finding_to_file_after_the_defects() -> None:
    made = reviewed(with_should())
    assert [(one.id, one.level, one.against) for one in made.findings] == [
        ("r1.1", "nit", "under"),
        ("r1.2", "should", "over"),
    ]
    assert made.findings[1].title == SHOULD.title
    assert made.to_file == ("r1.1", "r1.2")
    assert (made.counts.should, made.counts.outside) == (1, 1)


def test_a_record_of_the_old_form_reads_and_files_as_before() -> None:
    prior = decoded(OLD)
    assert prior.must is None
    assert prior.should_items == ()
    old = reviewed(replace(prior, must=()))
    assert old == reviewed(decoded({**OLD, "must": [], "should_items": []}))
    assert [one.id for one in old.findings] == ["r1.1"]
    assert old.to_file == ("r1.1",)
    written = msgspec.json.decode(msgspec.json.encode(reviewed(with_should())))
    keys = {field.encode_name for field in msgspec.structs.fields(Finding)}
    assert all(set(one) <= keys for one in written["findings"])
    assert set(msgspec.json.decode(msgspec.json.encode(old))) == set(written)


def test_a_should_that_is_not_over_or_not_counted_is_refused() -> None:
    under = replace(with_should(), should_items=(replace(SHOULD, against="under"),))
    found = review.decide(fresh(), world(), under, FACTS)
    assert not isinstance(found, Reviewed)
    assert found.code == "outside"
    assert found.why == (
        f'the should r1.2 of the change ("{SHOULD.title}") is under, and `should_items` '
        "lists only the shoulds over the bar"
    )
    uncounted = replace(with_should(), should=0)
    found = review.decide(fresh(), world(), uncounted, FACTS)
    assert not isinstance(found, Reviewed)
    assert found.why == (
        "`should_items` lists 1 shoulds over the bar, and `should` counts 0"
    )


def filed_task() -> Record:
    """The task after the review of `with_should`, nothing filed yet."""
    return task(**{**PREPARED, "reviews": (reviewed(with_should()),), "filed": ()})


def test_file_gives_the_should_an_item_worth_later_seen_in_the_change() -> None:
    record = filed_task()
    shelf = filing_place.Shelf(folder="docs/backlog")
    placed = filing.decide(record, world(), shelf, Flags())
    assert isinstance(placed, filing.Placed), placed
    worths = {one.finding: (one.disposition, one.worth) for one in placed.filed}
    assert worths == {"r1.1": ("item", "no"), "r1.2": ("item", "later")}
    should = next(one for one in placed.writes if one.defect.title == SHOULD.title)
    assert should.text.startswith("---\nworth: later\nwhere: note.py:write\n")
    assert "the base commit has it" not in should.text
    assert should.text.endswith(
        f"Seen in the change by review round 1 of task {record.task.slug} "
        f"({MOMENT.date().isoformat()}), as a should over the bar.\n"
    )
    held = filing.holds(record, world())
    assert held.why == (
        "2 findings to file wait for their place: defects outside the change, or shoulds "
        "of the change over the bar"
    )


@pytest.mark.parametrize("still_open", [False, True])
def test_file_takes_shoulds_from_the_latest_answered_change_review(
    *, still_open: bool
) -> None:
    first = reviewed(with_should())
    carried = replace(first.findings[1], id="r2.1")
    findings = (carried,) if still_open else ()
    latest = replace(
        first,
        attempt=2,
        findings=findings,
        to_file=tuple(finding.id for finding in findings),
    )
    silent = replace(latest, attempt=3, answered=(), findings=(), to_file=())
    waiting = filing.waiting(Landing(reviews=(first, latest, silent)))
    assert tuple(finding for _, finding in waiting) == (first.findings[0], *findings)


def test_the_pull_request_names_the_should_s_item_and_never_lists_it_as_seen() -> None:
    record = filed_task()
    landing = record.landing or Landing()
    item = "docs/backlog/a-note-over-10000-characters-loses-its-end.md"
    filed = (Filed(finding="r1.2", disposition="item", path=item, worth="later"),)
    landing = replace(landing, filed=filed)
    words = pr_words.words(landing.reviews[0], landing, "")
    assert words == (
        "; it saw 1 defect outside the change; 1 seen, not filed"
        f"; 1 should of the change over the bar, filed as `{item}`"
    )
    assert pr_outside.seen(landing, "") == (
        f"- `{DEFECT.where}`: {DEFECT.title}; under: {DEFECT.why}",
    )
    unfiled = replace(landing, filed=())
    assert all(SHOULD.title not in line for line in pr_outside.seen(unfiled, ""))
