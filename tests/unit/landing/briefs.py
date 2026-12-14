"""The two briefs of a review's inputs, as the review agent and the early read get them, for the
cases of `test_repair_lists.py` and `test_removed_tests.py`: the brief `lem land read SLUG`
publishes, and the early read's brief that `lem land early SLUG` publishes while a run of the
checks holds the task's lock, each as its record; over the fast task of
`test_early_work_of_its_run.py` (`Shop`), whose ports are bound to git's model."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import early_brief, review_brief
from unit.landing.test_early_work_of_its_run import SLUG, checks_ran

if TYPE_CHECKING:
    from unit.landing.test_early_work_of_its_run import Shop


def read_brief(place: Shop) -> review_brief.Brief:
    """The brief `lem land read SLUG` publishes, as its record."""
    told = place.lem("land", "read", SLUG)
    assert (told["code"], told.get("ok")) == (0, True), told
    found = (place.folder / told["result"]["path"]).read_bytes()
    return msgspec.json.decode(found, type=review_brief.Brief)


def early_read(place: Shop) -> early_brief.Read:
    """The early read's brief of a run of the checks on the tip now, which passed."""
    run = checks_ran(place, "passed", early=True)
    assert run.early is not None
    assert (run.early["code"], run.early.get("ok")) == (0, True), run.early
    found = (place.folder / run.early["result"]["read"]).read_bytes()
    return msgspec.json.decode(found, type=early_brief.Read)
