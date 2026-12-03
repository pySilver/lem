"""The bar as the review judges it (`model/landing/bar.py`): each lowered bar of the newest
answered review's list, with its verdict, as the reasons of green and their keys read it on
both tracks; the words of a review of Lem 0.4.16, whose list named the file alone; and the
records of that release, read and written."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.model.landing import bar, green, green_reason
from lem.records.landing.checks import Checked, Edited, Lowered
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


# A review of Lem 0.4.16: its list named each file its checks found, with no `what`, and the
# checks of that release kept how the bar is lower and the builder's reason.
OLD_WORD = Named(name="tests/t.py", why="the flag still ships in 2.1.", holds=False)
OLD_MARK = Lowered(
    path="tests/t.py",
    how="a test removed",
    reason="it tested a dead flag.",
    reviewer="the flag still ships in 2.1.",
    holds=False,
)
OLD_WORDS = (
    "the bar is lower in `tests/t.py` (a test removed). The builder: it tested a dead flag. "
    "The review: the flag still ships in 2.1."
)


def test_a_review_of_lem_0_4_16_reads_as_before() -> None:
    checked = replace(CHECKED, lowered=(OLD_MARK,))
    record = with_landing(reviewed(small(), OLD_WORD), checked=checked)
    [found] = green.found(record, ())
    assert found.text == OLD_WORDS
    # the key Lem 0.4.16 gave it, so that the owner's approval of it stands
    facts = ("tests/t.py", "a test removed")
    made = green_reason.made("lowered", OLD_WORDS, "tests/t.py", facts=facts)
    assert found.key == made.key
    # a word with no verdict leaves the reason the owner's to read; one that holds is none
    unjudged = replace(OLD_WORD, holds=None)
    assert green.reasons(
        with_landing(reviewed(small(), unjudged), checked=checked), ()
    ) == (OLD_WORDS,)
    held = replace(OLD_WORD, holds=True)
    assert not green.reasons(with_landing(reviewed(small(), held), checked=checked), ())
    # a run of the checks of this release keeps no mark: the review's word still counts
    [alone] = green.reasons(reviewed(small(), OLD_WORD), ())
    assert alone == (
        "the bar is lower in `tests/t.py`. The builder: no reason given. The review: the "
        "flag still ships in 2.1."
    )


# A run of the checks and a review as Lem 0.4.16 wrote them, with the keys of its bar.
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


def test_the_records_of_lem_0_4_16_are_read_and_keep_each_key_of_the_bar() -> None:
    checked = msgspec.json.decode(OLD_CHECKED, type=Checked)
    assert checked.lowered[0].how == "a test removed"
    assert checked.edited == (Edited(path="tests/t.py", kind="test"),)
    assert (checked.bar_base, checked.not_covered) == ("c" * 40, (".swift",))
    written = msgspec.json.decode(msgspec.json.encode(checked), type=dict[str, object])
    assert set(written) >= BAR_KEYS
    review = msgspec.json.decode(OLD_REVIEWED, type=Reviewed)
    assert review.lowered == (Named(name="tests/t.py", why="w", holds=True),)


class OldNamed(msgspec.Struct, kw_only=True):
    """A lowered bar's word as Lem 0.4.16 reads it: the file, the sentence and the verdict."""

    name: str
    why: str
    holds: bool | None = None


def test_lem_0_4_16_reads_a_word_this_release_writes() -> None:
    written = msgspec.json.encode(replace(REVIEWED, lowered=(SKIPPED,)))
    old = msgspec.json.decode(written, type=dict[str, object])
    entry = msgspec.convert(old["lowered"], type=tuple[OldNamed, ...])
    assert [(one.name, one.why, one.holds) for one in entry] == [
        (SKIPPED.name, SKIPPED.why, False)
    ]
    # a run of the checks of this release writes none of the bar's keys of that release
    fresh = msgspec.json.decode(msgspec.json.encode(CHECKED), type=dict[str, object])
    assert not BAR_KEYS & set(fresh)
