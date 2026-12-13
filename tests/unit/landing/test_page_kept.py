"""After a builder's repair of a conflict, the page's builder makes again only the parts the repair
touched, or the whole page when Lem cannot be sure what the old page was made from
(`model/landing/page_kept.py`, `docs/plans/2026-12-12-repair-page-keeps-what-did-not-change.md`,
task 1, criteria 2 and 4). The facts and the contract are `unit/landing/kept_facts.py`.
"""

from datetime import timedelta

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import explainer_given
from lem.model.landing import page_kept, page_stands
from lem.records.landing.explainer import Page
from lem.records.landing.start import Rebuilt
from unit.landing.kept_facts import (
    ALWAYS,
    BREAKS_TEST,
    EXPORT,
    EXPORT_TEST,
    GIFT_TEST,
    KEPT,
    LINES,
    NOTES,
    PARTS,
    RESOLUTION,
    ROUND,
    facts,
    lines_with,
)
from unit.landing.page_facts import EARLIER, lines_of, review_at
from unit.landing.page_landing import MIDDLE, OLD

# A commit after the repair's.
LATER = "e" * 40
CRITERIA = explainer_given.CRITERIA


def made_again(*parts: str, criteria: tuple[int, ...] = (3,)) -> page_kept.Remade:
    """The parts of the repair of 412 that each repair makes again, with `parts`, and the
    criteria `criteria`."""
    return page_kept.Remade(
        parts=ALWAYS | frozenset(parts),
        criteria=criteria,
        conflict=(EXPORT, EXPORT_TEST),
    )


def test_criterion_2_a_proof_whose_test_file_the_repair_changed_is_made_again() -> None:
    # The lines of the page read word for word as the old page's: criterion 3's proof line is
    # the same command with the same outcome, and the repair changed its test's file.
    assert page_kept.remade(facts()) == KEPT


TOUCHED = {
    "the verdict": (
        lines_with(explainer_given.VERDICT, "Green.", "Not green:\n- a must-fix"),
        made_again("verdict"),
    ),
    "the checks line": (
        lines_with(explainer_given.CHECKS, "6 commands", "7 commands"),
        made_again("checks"),
    ),
    "criterion 2's proof": (
        lines_with(CRITERIA, f"{BREAKS_TEST}`: passed", f"{BREAKS_TEST}`: failed"),
        made_again(criteria=(2, 3)),
    ),
    # A numbered step indented under criterion 2 is a line of criterion 2's block.
    "a step of criterion 2's case": (
        lines_with(CRITERIA, "A note of two lines", "A note of three lines"),
        made_again(criteria=(2, 3)),
    ),
    "the blocks of criteria 1 and 5": (
        {
            "lines": lines_of(
                PARTS
                | {
                    CRITERIA: PARTS[CRITERIA]
                    .replace("A gift note shows", "A gift note of 200 characters shows")
                    .replace("The board shows", "The board and the export show")
                }
            )
        },
        made_again(criteria=(1, 3, 5)),
    ),
    "a new criterion": (
        {
            "lines": lines_of(
                PARTS
                | {
                    CRITERIA: f"{PARTS[CRITERIA]}\n6. The note has a limit.\n   - no test: none"
                }
            )
        },
        made_again(criteria=(3, 6)),
    ),
    # A path git merged with no stop makes its proof again, and is no file of the conflict.
    "a test file of criterion 1 that both sides touched": (
        {"both": (GIFT_TEST,)},
        made_again(criteria=(1, 3)),
    ),
    "a repair that changed no file of a test": (
        {"resolution": replace(RESOLUTION, files=(EXPORT,))},
        page_kept.Remade(parts=ALWAYS, criteria=(), conflict=(EXPORT,)),
    ),
    "a decision taken for the owner": (
        lines_with(explainer_given.DECISIONS, "its own column", "the last column"),
        made_again("decisions"),
    ),
    "a decision the owner took": (
        {
            "lines": lines_of(
                PARTS | {explainer_given.HIS: "- Merge 1111111 (the owner)."}
            )
        },
        made_again("decisions"),
    ),
    # The builder copies the notes' decisions into each decision, and their open points into
    # what is still open.
    "the notes": (
        {"notes": NOTES.replace("keeps its form", "takes a new form")},
        made_again("decisions", "open"),
    ),
    "what keeps the pull request from green": (
        {
            "lines": lines_of(
                PARTS | {explainer_given.OPEN: "- The review found a must-fix."}
            )
        },
        made_again("open"),
    ),
    "a review of the repair after the old page": (
        {"reviews": (EARLIER, review_at(MOMENT + timedelta(hours=1)))},
        made_again("open"),
    ),
    "a silent review attempt after the old page": (
        {"reviews": (EARLIER, review_at(MOMENT + timedelta(hours=1), answered=()))},
        made_again("open"),
    ),
    "a look of the owner the new page opens with": (
        {"look": "20261125T110000Z"},
        made_again("since"),
    ),
}


@pytest.mark.parametrize("case", TOUCHED.values(), ids=TOUCHED.keys())
def test_criterion_2_a_part_is_made_again_when_what_it_tells_may_have_changed(
    case: tuple[dict[str, object], page_kept.Remade],
) -> None:
    changed, remade = case
    assert page_kept.remade(facts(**changed)) == remade


# A copy of a page that stood through a clean rebase, first made by a builder for `MIDDLE`.
COPY = Page(
    tip=OLD,
    made=True,
    at=MOMENT,
    round=ROUND,
    copied_from=MIDDLE,
    copied_round=ROUND - 1,
    first_tip=MIDDLE,
)
BUILT = "skills/app.js"
WHOLE = {
    "no tip proposed before": ({"proposed": None}, page_kept.Whole(cause="no-page")),
    "no page of the tip proposed before": (
        {"page": None},
        page_kept.Whole(cause="no-page"),
    ),
    "a page not made": (
        {"page": Page(tip=OLD, made=False, why="no skill", at=MOMENT, round=ROUND)},
        page_kept.Whole(cause="no-page"),
    ),
    "a page of another tip": (
        {"page": Page(tip=MIDDLE, made=True, at=MOMENT, round=ROUND)},
        page_kept.Whole(cause="no-page"),
    ),
    "no resolution": ({"resolution": None}, page_kept.Whole(cause="no-resolution")),
    "a resolution of another tip than the one proposed": (
        {"resolution": replace(RESOLUTION, before=MIDDLE)},
        page_kept.Whole(cause="no-resolution"),
    ),
    "a resolution that waits": (
        {"resolution": replace(RESOLUTION, after=OLD)},
        page_kept.Whole(cause="no-resolution"),
    ),
    "a commit after the repair": (
        {"tip": LATER},
        page_kept.Whole(cause="later-commit"),
    ),
    "only filed items after the repair": ({"tip": LATER, "items_only": True}, KEPT),
    "Lem's rebuild, with no builder's repair": (
        {
            "resolution": replace(RESOLUTION, files=(BUILT, f"{BUILT}.map")),
            "rebuilt": (
                Rebuilt(path=BUILT, command="npm run build"),
                Rebuilt(path=f"{BUILT}.map", command="npm run build", beside=True),
            ),
        },
        page_kept.Whole(cause="rebuilt"),
    ),
    # Criterion 4's case: pull request 340, whose page Lem 0.4.31 made with no kept copy.
    "a page of Lem 0.4.31": (
        {"kept": None, "notes_kept": None},
        page_kept.Whole(cause="no-lines"),
    ),
    "a kept copy of another round": (
        {"kept": f"{page_stands.first_line(OLD, ROUND - 1)}\n{LINES}"},
        page_kept.Whole(cause="no-lines"),
    ),
    "a kept copy of another tip": (
        {"kept": f"{page_stands.first_line(MIDDLE, ROUND)}\n{LINES}"},
        page_kept.Whole(cause="no-lines"),
    ),
    "a copy of a page whose first page kept no copy": (
        {"page": COPY, "first_kept": False},
        page_kept.Whole(cause="no-lines"),
    ),
    "a copy of a page whose first page kept its copy": ({"page": COPY}, KEPT),
}


@pytest.mark.parametrize("case", WHOLE.values(), ids=WHOLE.keys())
def test_criterion_4_the_builder_makes_the_whole_page_when_lem_cannot_be_sure(
    case: tuple[dict[str, object], page_kept.Remade | page_kept.Whole],
) -> None:
    changed, answer = case
    assert page_kept.remade(facts(**changed)) == answer
