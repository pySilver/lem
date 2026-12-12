"""A criterion's test that a base move breaks after the polish pass ended is named in the checks
(criterion 7 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 2, and
questions 2, 3 and 5 of its talk): the checks run a red test again at the pass's end only after a
rebase or a builder's resolution of a conflict that moved the branch in the second the pass ended
or later, or after a pass that made no commit (decision 12 of the task's record); a run with a test green at the pass's end keeps the
check's own refusal over all its red tests and still names the base's (decision 17); and a
recheck of an approved task that the checks refuse `base-broke` fails as a red one does."""

from datetime import timedelta

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.model.landing import base_broken, checks_red, merge_recheck
from lem.records.journal.landing import CheckEnd
from lem.records.landing.propose import Standing
from lem.records.landing.record import Landing
from lem.records.landing.start import Based, PassRun, Polished, Resolution
from unit.landing.broke import (
    REFERENCE,
    SEATS,
    WORDS,
    again,
    entry,
    polishing,
    run,
    said,
    tip_test,
)
from unit.landing.worlds import BASE, CHECKED, OTHER, PROPOSED, TIP

SECOND = timedelta(seconds=1)
# The pass's end, which the checks run a red test again at.
AFTER = "a" * 40
DONE = Polished(
    before=REFERENCE,
    after=AFTER,
    commits=1,
    run=PassRun(inputs="i", outcome="passed", tip=AFTER),
    at=MOMENT,
)
MOVED = Based(tip=TIP, base=BASE, before=AFTER, carried=False, at=MOMENT)
# A base step that took a builder's resolution of a conflict: it records the tip as it found it.
TOOK = replace(MOVED, before=TIP)
RESOLVED = Resolution(files=("README.md",), before=AFTER, after=TIP, base=BASE)
# Each landing after the pass, and the commit the checks run a red test again at, or None.
LANDINGS = {
    "a-rebase-in-the-second-the-pass-ended": (
        Landing(polished=DONE, based=MOVED),
        AFTER,
    ),
    "a-rebase-later": (
        Landing(polished=DONE, based=replace(MOVED, at=MOMENT + SECOND)),
        AFTER,
    ),
    "a-pass-with-no-commit-and-no-rebase": (
        Landing(polished=replace(DONE, commits=0, run=None)),
        AFTER,
    ),
    "a-rebase-before-the-pass-ended": (
        Landing(polished=DONE, based=replace(MOVED, at=MOMENT - SECOND)),
        None,
    ),
    "a-base-step-that-moved-nothing": (
        Landing(polished=DONE, based=replace(MOVED, tip=AFTER)),
        None,
    ),
    "no-rebase-after-a-pass-with-commits": (Landing(polished=DONE), None),
    "a-resolution-of-a-conflict-after-the-pass": (
        Landing(polished=DONE, based=TOOK, resolution=RESOLVED),
        AFTER,
    ),
    "a-resolution-that-waits": (
        Landing(polished=DONE, based=TOOK, resolution=replace(RESOLVED, after=AFTER)),
        None,
    ),
    "a-resolution-before-the-pass-ended": (
        Landing(
            polished=DONE,
            based=replace(TOOK, tip=AFTER, before=AFTER),
            resolution=replace(RESOLVED, before=OTHER, after=REFERENCE),
        ),
        None,
    ),
    "a-pass-not-done": (
        Landing(polished=replace(DONE, after=None, run=None), based=MOVED),
        None,
    ),
    "no-pass": (Landing(based=MOVED), None),
}


@pytest.mark.parametrize("landing", LANDINGS.values(), ids=LANDINGS.keys())
def test_the_checks_run_a_red_test_again_at_the_pass_s_end_only_after_a_base_move(
    landing: tuple[Landing, str | None],
) -> None:
    found, at = landing
    record = replace(polishing(), landing=found)
    assert base_broken.reference(record) == at


def test_a_test_green_at_the_pass_s_end_keeps_the_check_s_own_refusal() -> None:
    red = run(tip_test(1, SEATS, branch=1), tip_test(2, WORDS, branch=1))
    runs = (again(1, SEATS, 1), again(2, WORDS, 0))
    found = base_broken.judged(red, runs, reference=REFERENCE, at=MOMENT)
    assert found.named == (entry(1, SEATS),)
    assert said(found.refusal) == said(checks_red.failed(red))


def test_a_recheck_of_an_approved_task_refused_base_broke_fails_as_a_red_one() -> None:
    standing = Standing(tip=TIP, reasons_digest="r", by_act="merge", at=MOMENT)
    landing = Landing(standing=standing, proposed=replace(PROPOSED, base=OTHER))
    refused = replace(CHECKED, outcome="refused")
    end = CheckEnd(at=MOMENT, outcome="refused", say="the base broke a test")
    kept = merge_recheck.red(landing, refused, end, code="base-broke")
    assert kept is not None
    assert (kept.tip, kept.source, kept.kind, kept.by) == (TIP, "lem", "rule", "owner")
