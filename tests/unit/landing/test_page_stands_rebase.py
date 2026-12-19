"""Whether a page stands through a rebase (`model/landing/page_stands.py`,
`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, criteria 1 and 3): after a clean
rebase the rule finds the page of the tip proposed before standing; after a conflict, another
tree or a commit of the change gone into the base, the rule gives the cause, an agent makes a new
page for the new tip, and Lem takes its picture."""

import pytest

from lem.model.landing import page_stands
from lem.ports.git_facts import DiffStat
from unit.landing.page_facts import DIFF, facts
from unit.landing.page_landing import OLD

REBASED = {
    "a clean rebase": ({}, OLD),
    "a conflict or another tree": ({"onto": False}, page_stands.Fresh(cause="tree")),
    "a commit of the change gone into the base": (
        {"diff_now": DiffStat(paths=DIFF.paths, added=9, removed=3)},
        page_stands.Fresh(cause="files"),
    ),
}


@pytest.mark.parametrize("case", REBASED.values(), ids=REBASED.keys())
def test_a_page_stands_only_through_a_rebase_that_kept_the_change(
    case: tuple[dict[str, object], str | page_stands.Fresh],
) -> None:
    changed, found = case
    assert page_stands.stands(facts(**changed)) == found
