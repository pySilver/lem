"""A should of the change over the bar, as the review's record lists it under `should_items`:
`read --record` keeps it as a finding to file (`model/landing/review.py`, `review_outside.py`),
`file` gives it an item `worth: later` (`model/landing/filing.py`, `filing_place.py`), and the
pull request names its item and never lists it as seen outside the change
(`app/landing/pr_words.py`, `pr_outside.py`). An answer of the release before still decodes.
After the reviewer supplies its `must` list, it files without `should_items` as before."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.model.landing import review, review_due
from lem.model.landing.review_said import Outside, Said
from lem.records.landing.review import Finding, Reviewed
from unit.landing.worlds import PREPARED, TIP, task, world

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
