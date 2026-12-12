"""A clean rebase still gets a new page when the old one would read otherwise
(`model/landing/page_stands.py`, `app/landing/explainer_end.py`, `app/landing/pr_page.py`,
`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, tasks 1 to 3, criterion 4): the
rule gives the cause, `--made` keeps it in the page record it writes, and the pull request's body
says it in one line before its results."""

import html
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT
from lem.app.landing import (
    explainer_end,
    explainer_files,
    explainer_given,
    explainer_held,
    explainer_made,
    explainer_round,
    pr_page,
    pr_results,
)
from lem.app.landing.explainer_page import Ended
from lem.model.landing import page_stands
from lem.model.landing.propose_runs import SHORT
from lem.records.landing.explainer import Page
from lem.store import tasks
from unit.landing.page_facts import (
    EARLIER,
    LINES,
    NOTES,
    PARTS,
    ROUND,
    facts,
    lines_of,
    review_at,
)
from unit.landing.page_landing import (
    HTML,
    OLD,
    body_of,
    folder_of,
    opened,
    png,
    seen_at,
)
from unit.landing.worlds import TIP

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store import places

# What each part says after the change that a row names: one part differs, the rest stay.
CHANGED = {
    explainer_given.VERDICT: "Not green:\nThe review found a must-fix.",
    explainer_given.CHECKS: "Checks: 7 commands passed",
    explainer_given.CRITERIA: "1. The login works. Test: `tests/unit/test_login.py`, it passed on the base.",
    explainer_given.DECISIONS: "- The form keeps one field (the lead).",
    explainer_given.HIS: "- Merge 1111111 (the owner).",
    explainer_given.OPEN: "- The review found a must-fix.",
}
MARKDOWN = "# The change of fix-the-login\n{0}"


def told(heading: str) -> tuple[dict[str, object], page_stands.Fresh]:
    """A row whose lines now differ from the old page's in the part under `heading` only."""
    now = lines_of(PARTS | {heading: CHANGED[heading]})
    return {"lines": now}, page_stands.Fresh(cause="lines", part=heading)


RETOLD = {
    "the verdict": told(explainer_given.VERDICT),
    "the checks line": told(explainer_given.CHECKS),
    "a criterion's proof": told(explainer_given.CRITERIA),
    "a decision taken for the owner": told(explainer_given.DECISIONS),
    "a decision the owner took": told(explainer_given.HIS),
    "what keeps it from green": told(explainer_given.OPEN),
    "a review answered after the page": (
        {"reviews": (EARLIER, review_at(MOMENT + timedelta(hours=1)))},
        page_stands.Fresh(cause="review"),
    ),
    # A builder now gets the line that no review gave a usable answer
    # (`explainer_inputs.owed`), which the old page does not tell.
    "a silent review attempt after the page": (
        {"reviews": (EARLIER, review_at(MOMENT + timedelta(hours=1), answered=()))},
        page_stands.Fresh(cause="review"),
    ),
    "the notes' decisions": (
        {"notes": NOTES.replace("keeps its form", "takes a new form")},
        page_stands.Fresh(cause="notes"),
    ),
    "a look of the owner the new page opens with": (
        {"look": "20261125T110000Z"},
        page_stands.Fresh(cause="look"),
    ),
    "a look of the owner the old page opened with": (
        {
            "page": Page(
                tip=OLD, made=True, at=MOMENT, round=ROUND, since="20261125T090000Z"
            )
        },
        page_stands.Fresh(cause="look"),
    ),
    "no copy of the old page's lines": (
        {"kept": None},
        page_stands.Fresh(cause="no-lines"),
    ),
    "a copy of another round's lines": (
        {"kept": f"{page_stands.first_line(OLD, ROUND - 1)}\n{LINES}"},
        page_stands.Fresh(cause="no-lines"),
    ),
    "drafts of Lem 0.4.31 written after its page": (
        {"kept": None, "drafted": LINES, "drafted_at": MOMENT + timedelta(minutes=1)},
        page_stands.Fresh(cause="no-lines"),
    ),
}


@pytest.mark.parametrize("case", RETOLD.values(), ids=RETOLD.keys())
def test_a_clean_rebase_gets_a_new_page_when_the_old_one_would_read_otherwise(
    case: tuple[dict[str, object], page_stands.Fresh],
) -> None:
    changed, fresh = case
    assert page_stands.stands(facts(**changed)) == fresh


def drafted(folder: Path, tip: str, lines: tuple[str, ...]) -> explainer_made.Drafts:
    """The builder's three drafts of the page of `tip`, each with `lines` copied in."""
    found = explainer_made.drafts_of(folder, tip)
    assert found.picture is not None
    found.page.parent.mkdir(parents=True, exist_ok=True)
    shown = "".join(f"<p>{html.escape(line)}</p>" for line in lines)
    found.page.write_text(HTML.format(shown), encoding="utf-8")
    found.markdown.write_text(
        MARKDOWN.format("".join(f"\n{line}\n" for line in lines)), encoding="utf-8"
    )
    found.picture.write_bytes(png())
    return found


def made_after(space: places.Workspace, fresh: page_stands.Fresh) -> Page:
    """`lem land explainer --made` of a builder's page of `TIP`, where the rule asked again
    says `fresh`."""
    record = tasks.read(space.state, "fix-the-login")
    seen = seen_at(space, record, TIP)
    lines = explainer_held.held_lines(record, ())
    given = Ended(tip=TIP, drafts=drafted(seen.folder, TIP, lines))
    return explainer_end.ended(
        seen, given, 1, explainer_round.green_now, lambda _: fresh
    )


def test_criterion_4_the_cause_of_a_new_page_after_a_clean_rebase_is_kept_and_said(
    tmp_path: Path,
) -> None:
    space = opened(tmp_path)
    cause = page_stands.Fresh(cause="lines", part=explainer_given.CHECKS)
    made = made_after(space, cause)
    assert explainer_files.page_of(folder_of(space), TIP, MOMENT) == made
    assert (made.fresh, made.fresh_part) == ("lines", explainer_given.CHECKS)
    lines = body_of(made)
    head = lines[: lines.index(pr_results.LEAD)]
    (said,) = (line for line in head if pr_page.PARTS[explainer_given.CHECKS] in line)
    assert TIP[:SHORT] in said
    # a rebase with a conflict is no clean rebase: the page keeps no cause, and the text says
    # nothing of it
    conflict = made_after(space, page_stands.Fresh(cause="tree"))
    assert (conflict.fresh, conflict.fresh_part) == (None, None)
    assert body_of(conflict) == body_of(None)
