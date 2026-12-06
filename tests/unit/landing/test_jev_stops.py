"""Where Jev's read of an item the branch adds with `worth: no` stops a step
(`model/landing/jev_stops.py`, `app/landing/propose_jev.py`;
`docs/plans/2026-12-06-jev-worth-before-the-last-review.md`, task 2, criterion 4 and plan talk
question 1).

The review's read asks Jev about an item a builder filed before the review reads the tip: over
the bar it refuses once, and again while the item gives no reason, with a fix that names the
commit the review then reads. `propose` asks about an item no earlier step asked about: over
the bar it refuses once, with a fix that names no commit, and the next run passes with the
item's score on its line. Jev is the `FakeJudge` of the test's ports.
"""

import dataclasses
from typing import TYPE_CHECKING

import pytest

from fakes.outside import FakeJudge
from lem.app.landing import propose_jev, propose_marks
from lem.kernel.errors import Refusal
from lem.model.landing import items, jev_stops
from lem.model.landing import propose_jev as propose_asks
from lem.records.landing.review import JevRead
from lem.store import tasks
from unit.landing.test_filing_jev import landing_of, reads_of
from unit.landing.worlds import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import frame

PATH = "docs/backlog/the-readme-names-no-licence.md"
TITLE = "the README names no licence"
ITEM = (
    "---\nworth: no\nwhere: README.md\nadded: 2026-12-06\n---\n"
    f"# {TITLE}\n\nREADME.md ends after one sentence; a reader finds no licence\n"
)
REASON = "\nDecided against: one reader of the README asked for it.\n"


def asked_of(text: str) -> propose_asks.Asked:
    """The item of `text` as the tip has it, as Jev is asked about it."""
    found = items.read(PATH, text)
    assert found is not None
    return propose_asks.item_asked(found)


def again(context: frame.Context) -> frame.Context:
    """The context of the next run of a step, with the record as it is now."""
    record = tasks.read(context.workspace.state, context.record.task.slug)
    return dataclasses.replace(context, record=record)


def refusal_of(error: pytest.ExceptionInfo[Refusal]) -> tuple[str, str, str]:
    """A refusal's code, why and fix."""
    return error.value.code, error.value.why, error.value.fix


def test_the_read_stops_an_item_over_the_bar_until_it_gives_its_reason(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={TITLE: 0.81})
    context = landing_of(tmp_path, judge)
    bare = asked_of(ITEM)
    with pytest.raises(Refusal) as first:
        propose_jev.before_review(context, (bare,))
    code, why, fix = refusal_of(first)
    assert code == "jev-over"
    assert f'"{PATH}" (Jev: 0.81)' in why
    assert "`worth: later` in a commit" in fix
    assert "`Decided against:`" in fix
    assert "lem land next" in fix
    [kept] = reads_of(context)
    assert (kept.key, kept.score, kept.refused) == (bare.key, 0.81, True)
    # The item still gives no reason: the read stops again, and Jev is not asked again.
    with pytest.raises(Refusal) as second:
        propose_jev.before_review(again(context), (bare,))
    assert refusal_of(second)[0] == "jev-over"
    # The item gives its reason: the read goes on, and Jev is not asked again.
    reasoned = asked_of(ITEM + REASON)
    assert reasoned.key == bare.key
    propose_jev.before_review(again(context), (reasoned,))
    # `propose` finds the read of the review's read, and asks Jev nothing about the item.
    words, _ = propose_jev.read(again(context), (reasoned,))
    assert propose_marks.ending(words[PATH]) == "Jev: 0.81"
    assert len(judge.asked) == 1


def test_the_read_asks_nothing_more_for_an_item_under_the_bar(tmp_path: Path) -> None:
    judge = FakeJudge(over={TITLE: 0.30})
    context = landing_of(tmp_path, judge)
    found = propose_jev.before_review(context, (asked_of(ITEM),))
    words, _ = propose_jev.read(again(found), (asked_of(ITEM),))
    assert propose_marks.ending(words[PATH]) == "Jev: 0.30"
    assert len(judge.asked) == 1


def test_propose_stops_an_item_no_step_asked_about_once_and_names_no_commit(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={TITLE: 0.81})
    context = landing_of(tmp_path, judge)
    bare = asked_of(ITEM)
    with pytest.raises(Refusal) as first:
        propose_jev.read(context, (bare,))
    code, why, fix = refusal_of(first)
    assert code == "jev-over"
    assert f'"{PATH}" (Jev: 0.81)' in why
    assert "commit" not in fix
    assert "lem land propose" in fix
    # The next run passes with no `Decided against:` line, the score on the item's line.
    words, _ = propose_jev.read(again(context), (bare,))
    assert propose_marks.ending(words[PATH]) == "Jev: 0.81"
    assert len(judge.asked) == 1


def test_propose_does_not_stop_an_item_no_step_asked_about_under_the_bar(
    tmp_path: Path,
) -> None:
    judge = FakeJudge(over={TITLE: 0.30})
    context = landing_of(tmp_path, judge)
    words, _ = propose_jev.read(context, (asked_of(ITEM),))
    assert propose_marks.ending(words[PATH]) == "Jev: 0.30"
    assert len(judge.asked) == 1


@pytest.mark.parametrize(
    ("score", "refused", "reason", "at_read", "at_propose"),
    [
        (0.81, False, False, 0.81, 0.81),
        (0.81, True, False, 0.81, None),
        (0.81, True, True, None, None),
        (propose_asks.OVER_AT, False, True, propose_asks.OVER_AT, propose_asks.OVER_AT),
        (propose_asks.OVER_AT - 0.01, False, False, None, None),
    ],
    ids=["first", "refused-no-reason", "refused-reason", "at-the-bar", "under"],
)
def test_the_read_wants_a_reason_after_its_refusal_and_propose_does_not(
    *,
    score: float,
    refused: bool,
    reason: bool,
    at_read: float | None,
    at_propose: float | None,
) -> None:
    finding = asked_of(ITEM + REASON if reason else ITEM)
    read = JevRead(key=finding.key, at=world().now, score=score, refused=refused)
    assert jev_stops.BEFORE_REVIEW.blocks(finding, read) == at_read
    assert jev_stops.AT_PROPOSE.blocks(finding, read) == at_propose
