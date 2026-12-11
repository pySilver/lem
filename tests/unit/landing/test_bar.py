"""The bar as the review judges it (`model/landing/bar.py`): each lowered bar of the newest
answered review's list, with its verdict, as the reasons of green and their keys read it on
both tracks; a review of Lem 0.4.17, which did not judge the bar; and the records of that
release, read and written; and the lowered bars of one file put together, one entry for each
file in the body and at its head (`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`,
criteria 1, 2 and 3)."""

import re
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import pr_checks
from lem.model.landing import bar, green, green_reason
from lem.records.landing.checks import ChangeSize, Checked, Edited, Lowered
from lem.records.landing.record import Landing
from lem.records.landing.review import Named, Reviewed
from unit.landing.proposals import full, small, with_landing
from unit.landing.worlds import CHECKED, REVIEWED

if TYPE_CHECKING:
    from lem.records.record import Record

# One lowered bar as a review of this release writes it: a test marked to skip, at its line.
SKIPPED = Named(
    name="tests/test_login.py",
    line=12,
    what="a test of the expired token is marked to skip",
    reason="the token check moved to the gateway.",
    holds=False,
    why="the login still reads the token, so the test has work to do",
)
# The words of that bar as a reason the pull request is not green.
SKIPPED_WORDS = (
    "the bar is lower in `tests/test_login.py` (a test of the expired token is marked to "
    "skip). The builder: the token check moved to the gateway. The review: the login still "
    "reads the token, so the test has work to do"
)


def reviewed(record: Record, *lowered: Named, **fields: object) -> Record:
    """The record whose one review lists `lowered`, with `fields` over the review."""
    review = replace(REVIEWED, lowered=lowered, **fields)
    return with_landing(record, reviews=(review,))


def test_a_lowered_bar_the_review_does_not_hold_is_a_reason_on_both_tracks() -> None:
    for track in (small(), full()):
        assert green.reasons(reviewed(track, SKIPPED), ()) == (SKIPPED_WORDS,)
        held = replace(SKIPPED, holds=True, why="the gateway's test holds the rule now")
        assert green.reasons(reviewed(track, held), ()) == ()
        assert green.reasons(reviewed(track), ()) == ()


def test_a_reason_the_review_did_not_find_is_named_as_none_given() -> None:
    bare = replace(SKIPPED, reason=None, why="no reason is given for the skip")
    [said] = green.reasons(reviewed(small(), bare), ())
    assert "The builder: no reason given. The review: no reason is given" in said


def test_the_newest_answered_review_gives_the_list() -> None:
    first = replace(REVIEWED, lowered=(SKIPPED,))
    second = replace(REVIEWED, attempt=2, lowered=())
    silent = replace(REVIEWED, attempt=3, answered=(), lowered=())
    record = with_landing(small(), reviews=(first, second, silent))
    assert bar.listed(record.landing or Landing()) == ()
    assert bar.reasons(record.landing or Landing()) == ()
    # with no answered review there is no list, and the review's own reason says so
    none = with_landing(small(), reviews=(silent,))
    assert bar.listed(none.landing or Landing()) is None
    assert green.reasons(none, ()) == ("no review read the change",)


def test_the_key_of_a_lowered_bar_is_its_file_and_what_it_is() -> None:
    [key] = (one.key for one in green.found(reviewed(small(), SKIPPED), ()))
    assert (key.kind, key.subject) == ("lowered", "tests/test_login.py")
    # another line or another sentence of the review is the same bar
    moved = replace(SKIPPED, line=40, why="the test still has work to do")
    [same] = (one.key for one in green.found(reviewed(small(), moved), ()))
    assert same == key
    # another bar in the same file is a new key, which holds the owner's approval
    other = replace(SKIPPED, what="an assertion of the token's expiry is removed")
    [new] = (one.key for one in green.found(reviewed(small(), other), ()))
    assert new != key


# A review of Lem 0.4.17: its list named only the files its checks found, and it says nothing
# of judging the bar (`bar_listed`); the checks of that release kept their marks.
OLD_MARK = Lowered(
    path="tests/unit/guides/test_guides.py",
    how="1 assertion(s) fewer",
    reason="the case is removed on the owner's word.",
)
OLD_REVIEW = replace(REVIEWED, lowered=(), bar_listed=False)


def test_a_review_of_lem_0_4_17_judged_no_bar_and_keeps_the_request_not_green() -> None:
    # the record of guide-word-aim-is-no-gate: marks on record, an answered review, no verdict
    checked = replace(CHECKED, lowered=(OLD_MARK,))
    record = with_landing(small(), checked=checked, reviews=(OLD_REVIEW,))
    [found] = green.found(record, ())
    assert found.text == bar.UNJUDGED
    assert (found.key.kind, found.key.subject) == ("lowered", None)
    # the marks of that release are read nowhere: the same reason with none on record
    plain = with_landing(small(), reviews=(OLD_REVIEW,))
    assert [one.key for one in green.found(plain, ())] == [found.key]
    # the next review of this release judges the bar: an empty list is green
    judged = replace(REVIEWED, attempt=2)
    assert green.reasons(with_landing(record, reviews=(OLD_REVIEW, judged)), ()) == ()


# A run of the checks and a review as Lem 0.4.17 wrote them, with the keys of its bar.
SHAS = {"tip": "a" * 40, "tree": "b" * 40, "base": "c" * 40}
OLD_CHECKED = msgspec.json.encode(
    {
        **SHAS,
        "inputs": "i",
        "outcome": "passed",
        "at": "2026-12-02T10:00:00Z",
        "lowered": [
            {
                "path": "tests/t.py",
                "how": "a test removed",
                "line": "x",
                "reason": "r",
                "reviewer": "w",
                "holds": True,
            }
        ],
        "bar_base": "c" * 40,
        "edited": [{"path": "tests/t.py", "kind": "test"}],
        "not_covered": [".swift"],
        "size": {"files": 2, "lines": 900, "in_parts": True},
    }
)
OLD_REVIEWED = msgspec.json.encode(
    {
        "attempt": 1,
        "tip": "a" * 40,
        "of": "change",
        "scope": "whole",
        "floor": "read",
        "kind": "read",
        "careful": False,
        "careful_why": "none",
        "answered": ["claude"],
        "lowered": [{"name": "tests/t.py", "why": "w", "holds": True}],
        "at": "2026-12-02T10:00:00Z",
    }
)
BAR_KEYS = frozenset(("lowered", "bar_base", "edited", "not_covered"))


def test_the_records_of_lem_0_4_17_are_read_and_keep_each_key_of_the_bar() -> None:
    checked = msgspec.json.decode(OLD_CHECKED, type=Checked)
    assert checked.lowered[0].how == "a test removed"
    assert checked.edited == (Edited(path="tests/t.py", kind="test"),)
    assert (checked.bar_base, checked.not_covered) == ("c" * 40, (".swift",))
    written = msgspec.json.decode(msgspec.json.encode(checked), type=dict[str, object])
    assert set(written) >= BAR_KEYS
    # the size's word that the review came in parts, which no reader of this release reads
    assert checked.size == ChangeSize(files=2, lines=900, in_parts=True)
    assert msgspec.convert(written["size"], type=dict[str, object])["in_parts"] is True
    review = msgspec.json.decode(OLD_REVIEWED, type=Reviewed)
    assert review.lowered == (Named(name="tests/t.py", why="w", holds=True),)


class OldNamed(msgspec.Struct, kw_only=True):
    """A lowered bar's word as Lem 0.4.17 reads it: the file, the sentence and the verdict."""

    name: str
    why: str
    holds: bool | None = None


def test_lem_0_4_17_reads_a_word_this_release_writes() -> None:
    written = msgspec.json.encode(replace(REVIEWED, lowered=(SKIPPED,)))
    old = msgspec.json.decode(written, type=dict[str, object])
    # a key beside the old ones, which that release reads past
    assert old["bar_listed"] is True
    entry = msgspec.convert(old["lowered"], type=tuple[OldNamed, ...])
    assert [(one.name, one.why, one.holds) for one in entry] == [
        (SKIPPED.name, SKIPPED.why, False)
    ]
    # a run of the checks of this release writes none of the bar's keys of that release
    fresh = msgspec.json.decode(msgspec.json.encode(CHECKED), type=dict[str, object])
    assert not BAR_KEYS & set(fresh)


# ---- the lowered bars of one file, put together (criteria 1, 2 and 3) ----

# The branch deletes `test_a` and `test_b` from one file and `test_c` from another; the review
# lists one entry for each deleted test, and holds none of their reasons.
DATES = "tests/unit/test_dates.py"
REFUNDS = "tests/unit/test_refunds.py"
TEST_A = Named(
    name=DATES,
    what="`test_a` deleted",
    reason="the parser it tested is gone.",
    holds=False,
    why="the parser still reads each date of the import",
)
TEST_B = Named(
    name=DATES,
    what="`test_b` deleted",
    reason="another case checks the leap day.",
    holds=False,
    why="no other case reads the leap day",
)
TEST_C = Named(
    name=REFUNDS,
    what="`test_c` deleted",
    reason="the refund rule moved to the gateway.",
    holds=False,
    why="the app still rounds each refund",
)


def counts_of(line: str) -> set[str]:
    """Each number that a line says, as its digits."""
    return set(re.findall(r"\b\d+\b", line))


def file_lines(landing: Landing) -> list[str]:
    """The lines of the body's bar that name a file of the branch's lowered bars."""
    return [
        line
        for line in pr_checks.lowered_lines(landing)
        if DATES in line or REFUNDS in line
    ]


def test_the_body_names_each_file_once_with_the_count_of_its_lowered_bars() -> None:
    record = reviewed(full(), TEST_A, TEST_B, TEST_C)
    lines = file_lines(record.landing or Landing())
    # one line for each file, in the review's order, and no line for each test
    assert len(lines) == 2
    dates, refunds = lines
    assert (REFUNDS in dates, DATES in refunds) == (False, False)
    assert DATES in dates
    assert REFUNDS in refunds
    # its count of lowered bars, two and one
    assert "2" in counts_of(dates)
    assert "1" in counts_of(refunds)
    # the builder's reason and the review's sentence of its first entry not held
    assert "the parser it tested is gone" in dates
    assert TEST_A.why in dates
    assert "the refund rule moved to the gateway" in refunds
    assert TEST_C.why in refunds


def test_the_head_names_each_file_once_and_keeps_one_key_for_each_test() -> None:
    record = reviewed(full(), TEST_A, TEST_B, TEST_C)
    found = [one for one in green.found(record, ()) if one.key.kind == "lowered"]
    texts = green_reason.texts(tuple(found))
    assert [DATES in one for one in texts].count(True) == 1
    assert [REFUNDS in one for one in texts].count(True) == 1
    assert len(texts) == 2
    # the keys stay one for each test not held, as Lem 0.4.28 writes them, so that each
    # approval of the owner keeps its keys across the update; a file of one test keeps its words
    assert [one.key for one in found] == [
        green_reason.made("lowered", None, one.name, facts=(one.name, one.what)).key
        for one in (TEST_A, TEST_B, TEST_C)
    ]
    assert (
        "the bar is lower in `tests/unit/test_refunds.py` (`test_c` deleted). The builder: "
        "the refund rule moved to the gateway. The review: the app still rounds each refund"
    ) in texts


def test_a_file_with_one_reason_held_and_one_not_stays_at_the_head_and_not_green() -> (
    None
):
    held = replace(TEST_A, holds=True, why="the parser is gone with the change")
    record = reviewed(full(), held, TEST_B)
    lines = file_lines(record.landing or Landing())
    assert len(lines) == 1
    dates = lines[0]
    # 1 of its 2 lowered bars has a reason the review does not hold, and the line says which
    assert {"1", "2"} <= counts_of(dates)
    assert TEST_B.why in dates
    lowered = [one for one in green.found(record, ()) if one.key.kind == "lowered"]
    assert [DATES in (one.text or "") for one in lowered].count(True) == 1
    assert green.reasons(record, ()) != ()
