"""A rebase that changed the change stands no page (`model/landing/page_stands.py`,
`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 1, criterion 3): after a
conflict, another tree or a commit of the change gone into the base, the rule gives the cause,
and an agent makes a new page and picture for the new tip, as today."""

import pytest

from lem.model.landing import page_stands
from lem.ports.git_facts import DiffStat
from unit.landing.page_facts import DIFF, facts

REBASED = {
    "a conflict or another tree": ({"onto": False}, "tree"),
    "a commit of the change gone into the base": (
        {"diff_now": DiffStat(paths=DIFF.paths, added=9, removed=3)},
        "files",
    ),
}


@pytest.mark.parametrize("case", REBASED.values(), ids=REBASED.keys())
def test_a_rebase_that_changed_the_change_stands_no_page(
    case: tuple[dict[str, object], str],
) -> None:
    changed, cause = case
    assert page_stands.stands(facts(**changed)) == page_stands.Fresh(cause=cause)
