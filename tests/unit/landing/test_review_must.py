"""Each must-fix of a review keeps its place on the record
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 1; criteria 5, 7 and 11): the
review agent lists each must-fix it counts (`must` of `review-N.json`), `read --record` refuses an
answer whose list is missing or not of its count, and the task's record keeps each one as a
finding of its own id beside the counts, in a key that the release before reads past."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from inline_snapshot import snapshot
from msgspec.structs import replace

from lem.app.landing import review_changes
from lem.kernel.errors import Refusal
from lem.model.landing import review, review_due
from lem.model.landing.careful import Edits
from lem.model.landing.review_must import Must
from lem.model.landing.review_said import Said
from lem.records.base import Frozen
from lem.records.landing.review import Counts, Finding, Reviewed
from unit.landing.worlds import PREPARED, REVIEWED, TIP, task, world

if TYPE_CHECKING:
    from lem.records.record import Record

FACTS = review_due.Facts()
# The two must-fix of the third round of the task of PR 242, as its review named them.
FIRST = Must(
    where="src/lem/addons/inbox/body.py:CHOICES",
    title="the decision is not first",
    what="the breaker's message opens with the run of the checks, the choices come last",
)
SECOND = Must(
    where="skills/lem/assets/lem.css",
    title="the page breaks at 375 pixels",
    what="the answer buttons overflow the screen of an iPhone",
)


def said(**fields: object) -> Said:
    """A read of attempt 1 for `TIP` that answered, found no lowered bar, calls the change not
    careful, and lists no must-fix, with `fields` over it."""
    made = Said(
        attempt=1,
        tip=TIP,
        kind="read",
        answered=("claude",),
        lowered=(),
        must=(),
        careful=False,
        careful_why="it reaches no topic",
    )
    return replace(made, **fields)


def fresh() -> Record:
    """A fast-track task whose checks passed on `TIP`, with no review yet."""
    return task(**{**PREPARED, "reviews": (), "filed": ()})


def decided(form: Said) -> Reviewed:
    made = review.decide(fresh(), world(), form, FACTS)
    assert isinstance(made, Reviewed), made
    return made


def refused(form: Said) -> Refusal:
    made = review.decide(fresh(), world(), form, FACTS)
    assert isinstance(made, Refusal), made
    return made


def test_each_must_fix_is_kept_with_its_id_place_title_and_what() -> None:
    made = decided(said(must_fix=2, must=(FIRST, SECOND)))
    assert made.must == (
        Finding(
            id="m1.1",
            level="must-fix",
            where=FIRST.where,
            title=FIRST.title,
            what=FIRST.what,
            against="over",
        ),
        Finding(
            id="m1.2",
            level="must-fix",
            where=SECOND.where,
            title=SECOND.title,
            what=SECOND.what,
            against="over",
        ),
    )
    assert made.counts == Counts(must_fix=2)
    # the task's record keeps them beside the counts
    kept = review_changes.recorded(fresh(), review=made, world=world(), edits=Edits())
    assert kept.landing is not None
    assert kept.landing.reviews[-1].must == made.must


def test_an_answer_with_no_list_of_its_must_fix_is_refused_and_written_from_its_file() -> (
    None
):
    found = refused(said(must_fix=2, must=None))
    assert (found.code, found.why, found.fix) == snapshot(
        (
            "must",
            "the record gives no `must`: an answered review lists each must-fix it counts, and `[]` says that it counts none",
            'write "must" into the record from reviews/review-1.md, the review\'s own file: one {"where": FILE or FILE:SYMBOL, "title": A FEW WORDS, "what": WHAT IT FOUND} for each must-fix it names, as many as `must_fix` counts, or "must": [] for none; no new review runs',
        )
    )
    # a record of the release before's prompt, with no must-fix and no list, is refused too
    assert refused(said(must=None)).code == "must"
    # `[]` says that it counts none
    assert decided(said()).must == ()


@pytest.mark.parametrize(
    ("count", "listed", "why"),
    [
        (
            2,
            (FIRST,),
            "the record counts 2 must-fix in `must_fix` and lists 1 in `must`: each must-fix it counts is one entry of the list",
        ),
        (
            1,
            (FIRST, SECOND),
            "the record counts 1 must-fix in `must_fix` and lists 2 in `must`: each must-fix it counts is one entry of the list",
        ),
        (
            0,
            (FIRST,),
            "the record counts 0 must-fix in `must_fix` and lists 1 in `must`: each must-fix it counts is one entry of the list",
        ),
    ],
    ids=["fewer", "more", "none-counted"],
)
def test_a_list_that_is_not_one_entry_for_each_counted_must_fix_is_refused(
    count: int, listed: tuple[Must, ...], why: str
) -> None:
    found = refused(said(must_fix=count, must=listed))
    assert (found.code, found.why) == ("must", why)


# `Reviewed` as Lem 0.4.27, the release before this one, reads it: every key of this release's
# but `must`, each with its type and its default (no key of `Reviewed` has a factory).
BEFORE = msgspec.defstruct(
    "ReviewedOf0427",
    [
        (field.name, field.type)
        if field.required
        else (field.name, field.type, field.default)
        for field in msgspec.structs.fields(Reviewed)
        if field.name != "must"
    ],
    bases=(Frozen,),
    kw_only=True,
    frozen=True,
)
ROUND_THREE = replace(
    REVIEWED, findings=(), to_file=(), counts=Counts(must_fix=2), attempt=3
)


def test_a_review_the_release_before_recorded_reads_with_its_counts_and_no_list() -> (
    None
):
    written = msgspec.json.encode(
        msgspec.convert(ROUND_THREE, BEFORE, from_attributes=True)
    )
    assert b'"must"' not in written
    read = msgspec.json.decode(written, type=Reviewed)
    assert (read.counts, read.must) == (Counts(must_fix=2), ())
    assert read == ROUND_THREE


def test_the_release_before_reads_past_the_list_and_finds_each_old_key() -> None:
    made = decided(said(must_fix=2, must=(FIRST, SECOND)))
    written = msgspec.json.encode(made)
    unlisted = msgspec.json.encode(replace(made, must=()))
    new = msgspec.json.decode(written, type=dict[str, object])
    old = msgspec.json.decode(unlisted, type=dict[str, object])
    # the list is a key beside the old ones, and each old key keeps its value
    assert set(new) - set(old) == {"must"}
    assert {key: new[key] for key in old} == old
    before = msgspec.json.decode(written, type=BEFORE)
    assert before == msgspec.json.decode(unlisted, type=BEFORE)
    assert msgspec.structs.asdict(before)["counts"] == Counts(must_fix=2)
