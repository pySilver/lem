"""The pull request says that its page stands (`app/landing/pr_page.py`, `pr_results.py`,
`pr_text.py`, `docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 3, criterion
2): before its results, the body says for which tip the page was made and that it holds for the
tip now, and its checks line names that tip and each command that passed on it."""

from fakes.records import MOMENT
from lem.app.landing import pr_page, pr_results
from lem.model.landing.propose_runs import SHORT
from lem.records.landing.explainer import Page
from unit.landing.page_landing import MIDDLE, OLD, OUTCOMES, body_of
from unit.landing.worlds import TIP


def test_criterion_2_near_the_top_the_pull_request_says_the_page_stands_for_the_tip() -> (
    None
):
    copy = Page(
        tip=TIP,
        made=True,
        at=MOMENT,
        round=3,
        copied_from=MIDDLE,
        copied_round=2,
        first_tip=OLD,
    )
    lines = body_of(copy)
    results = lines.index(pr_results.LEAD)
    (said,) = (line for line in lines[:results] if OLD[:SHORT] in line)
    assert TIP[:SHORT] in said
    assert said == pr_page.line_of(copy)
    commands = [found.command for found in OUTCOMES]
    (checks,) = (
        line
        for line in lines[results + 1 : results + 6]
        if all(command in line for command in commands)
    )
    assert TIP[:SHORT] in checks
