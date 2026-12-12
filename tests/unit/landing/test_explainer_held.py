"""The check of the owner's merge page (`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`,
criterion 2): each decision taken for him is on the page by its line, counted, so that a
decision whose line an earlier one has, Yes, No, then Yes again for the same question
(decision 23 of `docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`), needs a line of
its own on the page too."""

from lem.app.landing import explainer_held, pr_decisions
from unit.landing.proposals import picked

PAGE = "page.html"


def test_a_page_that_holds_a_repeated_line_once_leaves_out_the_later_decision() -> None:
    yes = picked(1, "Keep the empty cell?", "Yes", "lem")
    no = picked(2, "Keep the empty cell?", "No", "lem")
    yes_again = picked(3, "Keep the empty cell?", "Yes", "lem")
    decisions = (yes, no, yes_again)
    first, said_no = (pr_decisions.line_of(found, "agent") for found in (yes, no))
    assert pr_decisions.line_of(yes_again, "agent") == first
    once = ((PAGE, f"{first} {said_no}"),)
    left = explainer_held.left_out(once, decisions, "agent")
    assert left == explainer_held.LACKS.format(3, yes_again.what, PAGE)
    twice = ((PAGE, f"{first} {said_no} {first}"),)
    assert not explainer_held.left_out(twice, decisions, "agent")
