"""The rule of a page that stands (`model/landing/page_stands.py`,
`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 1, criteria 1, 3 and 4): from
the facts the step `explainer` gathers, the tip whose page and picture stand for the tip now, or
the cause why an agent makes a new page.

The contract these cases call, written before the code:

- `page_stands.Facts`, a frozen msgspec record of keyword fields: `proposed`, the tip proposed before (None
  when none was); `page`, its page record, and `picture`, whether its picture reads; `onto`,
  whether git's merge of that tip onto origin's base now is clean and is the tree of the tip now;
  `reviews`, the landing's reviews; `lines`, the lines Lem gives a page builder now
  (`explainer_given.text_of`); `kept`, the text of `explainer/OLDTIP/lines.md`, its first line
  (`first_line`), a newline, then the lines the old page was made from, or None; `drafted` and
  `drafted_at`, the drafts' lines file of the old tip and its modification time, for a page of
  Lem 0.4.31, which keeps no copy (None when there is none); `notes_kept` and `notes`, the
  notes the old page was made from and `notes.md` now; `diff_before` and `diff_now`, git's
  `diff_stat` of the old tip from its base and of the tip now from the base now; `look`, the
  owner's look a page of the tip now would open with (None on a first look).
- `page_stands.first_line(tip, round)`: the first line of the kept copy, which names the tip and
  the round its page was made for.
- `page_stands.stands(facts)`: the tip whose page stands, or `page_stands.Fresh(cause, part)`:
  the key of the cause (`no-page`, `tree`, `files`, `review`, `lines`, `notes`, `look`,
  `no-lines`) and, for `lines`, the heading of the first part of the lines that differs, as
  `explainer_given` writes it; None for every other cause.
"""

from datetime import datetime, timedelta

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import explainer_given
from lem.model.landing import page_stands
from lem.ports.git_facts import DiffStat
from lem.records.landing.explainer import Page
from lem.records.landing.review import Reviewed

OLD = "a" * 40
ROUND = 3
PAGE = Page(tip=OLD, made=True, at=MOMENT, round=ROUND)
DIFF = DiffStat(paths=("src/lem/model/landing/login.py",), added=12, removed=3)
NOTES = (
    "# Notes\n\n## Decisions\n\n- The login keeps its form: the owner reads it daily.\n"
)
PARTS = {
    explainer_given.VERDICT: "Green.",
    explainer_given.CHECKS: "Checks: 6 commands passed",
    explainer_given.CRITERIA: "1. The login works. Test: `tests/unit/test_login.py`, it failed on the base.",
    explainer_given.DECISIONS: "- The form keeps its two fields (the lead).",
    explainer_given.HIS: explainer_given.NONE,
    explainer_given.OPEN: explainer_given.GREEN,
}
# What each part says after the change that a row names: one part differs, the rest stay.
CHANGED = {
    explainer_given.VERDICT: "Not green:\nThe review found a must-fix.",
    explainer_given.CHECKS: "Checks: 7 commands passed",
    explainer_given.CRITERIA: "1. The login works. Test: `tests/unit/test_login.py`, it passed on the base.",
    explainer_given.DECISIONS: "- The form keeps one field (the lead).",
    explainer_given.HIS: "- Merge 1111111 (the owner).",
    explainer_given.OPEN: "- The review found a must-fix.",
}


def lines_of(parts: dict[str, str]) -> str:
    """A lines file in the form of `explainer_given.text_of`, each part under its heading."""
    shown = [explainer_given.TITLE.format("fix-the-login"), ""]
    for heading, text in parts.items():
        shown.extend((heading, "", text, ""))
    return "\n".join(shown)


def review_at(at: datetime) -> Reviewed:
    """An answered review of the change at the moment `at`."""
    return Reviewed(
        attempt=1,
        tip=OLD,
        of="change",
        scope="whole",
        floor="read",
        kind="read",
        answered=("codex",),
        at=at,
    )


LINES = lines_of(PARTS)
EARLIER = review_at(MOMENT - timedelta(hours=1))
# The facts of a clean rebase that changed nothing a page tells: criterion 1's case.
STANDING = page_stands.Facts(
    proposed=OLD,
    page=PAGE,
    picture=True,
    onto=True,
    reviews=(EARLIER,),
    lines=LINES,
    kept=f"{page_stands.first_line(OLD, ROUND)}\n{LINES}",
    drafted=None,
    drafted_at=None,
    notes_kept=NOTES,
    notes=NOTES,
    diff_before=DIFF,
    diff_now=DIFF,
    look=None,
)


def facts(**changed: object) -> page_stands.Facts:
    """The facts of criterion 1's clean rebase, with the fields `changed` names."""
    return replace(STANDING, **changed)


def test_the_page_of_the_tip_proposed_before_stands_through_a_clean_rebase() -> None:
    assert page_stands.stands(facts()) == OLD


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
