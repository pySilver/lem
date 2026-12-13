"""The facts of the rule of the touched parts (`model/landing/page_kept.py`,
`docs/plans/2026-12-12-repair-page-keeps-what-did-not-change.md`, task 1) for its cases: a
builder's repair of a conflict of pull request 412 (`REPAIRED`, criteria 1 and 2's case), changed
by the fields a case names.

The contract the cases call, written before the code:

- `page_kept.Facts`, a frozen msgspec record of keyword fields: `proposed`, the tip proposed
  before (None when none was); `page`, its page record; `tip`, the tip now; `items_only`, whether
  only commits that add filed items join `Resolution.after` to the tip now (`World.items_from`);
  `resolution`, the landing's resolution of a conflict (`records/landing/start.Resolution`, None
  when there is none); `rebuilt`, the rebuilds of the move that made it (`Based.rebuilt` of the
  move whose tip is `Resolution.after`, as `app/landing/pr_rebuilt.by_lem` gives them, with
  `Rebuilt.beside`); `both`, each path that both the change and the base touched since the old
  proposal; `edited`, each path the builder's repair changed beyond git's stops; `first_kept`, whether the page the old page was first made from (`Page.first()`) has
  its own kept copy; `kept`, the text of `explainer/OLDTIP/lines.md`, its first line
  (`page_stands.first_line`), a newline, then the lines the old page was made from, or None;
  `notes_kept` and `notes`, the notes the old page was made from and `notes.md` now (None where
  there are none); `lines`, the lines Lem gives a page builder now (`explainer_given.text_of`);
  `reviews`, the landing's reviews; `criteria`, the task's criteria with the files of each test
  (`records/criterion.Criterion`); `look`, the owner's look a page now opens with (None on a
  first look).
- `page_kept.remade(facts)`: `page_kept.Remade(parts, criteria, conflict)`, the parts to make
  again as a frozenset of keys (`since`, `verdict`, `checks`, `decisions`, `today`, `open`,
  `files`, `repair`), the numbers of the criteria to make again in their order, and the conflict
  files in the order of `Resolution.files`; or `page_kept.Whole(cause)`, why the builder makes the
  whole page, the first that holds: `no-page`, `no-resolution`, `later-commit`, `rebuilt`,
  `no-lines`.
"""

from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import explainer_given
from lem.model.landing import page_kept, page_stands
from lem.records.criterion import Criterion, CriterionTest
from lem.records.landing.explainer import Page
from lem.records.landing.start import Resolution
from unit.landing.page_facts import EARLIER, NOTES, lines_of
from unit.landing.page_landing import OLD
from unit.landing.worlds import TIP

ROUND = 3
# The base the old proposal's checks ran on, and the base the repair was made on.
OLD_BASE = "b" * 40
NEW_BASE = "c" * 40
EXPORT = "src/shop/export.py"
EXPORT_TEST = "tests/unit/test_export.py"
GIFT_TEST = "tests/unit/test_gift_note.py"
BREAKS_TEST = "tests/unit/test_note_breaks.py"
PAGE = Page(tip=OLD, made=True, at=MOMENT, round=ROUND)
RESOLUTION = Resolution(
    files=(EXPORT, EXPORT_TEST), before=OLD, after=TIP, base=NEW_BASE
)


def tested(number: int, text: str, path: str) -> Criterion:
    """Criterion `number` with one test, which runs the file `path`."""
    test = CriterionTest(command=f"pytest {path}", files=(path,))
    return Criterion(number=number, text=text, tests=(test,))


def untested(number: int, text: str) -> Criterion:
    """Criterion `number` with no test."""
    return Criterion(
        number=number, text=text, no_test="a layout of the export, no topic"
    )


CRITERIA = (
    tested(1, "A gift note shows in the export.", GIFT_TEST),
    tested(2, "The note keeps its line breaks.", BREAKS_TEST),
    tested(3, "The export names each note's order.", EXPORT_TEST),
    untested(4, "An empty note leaves its cell empty."),
    untested(5, "The board shows the note."),
)
# The criteria part of the lines, one block per criterion; criterion 2's case has a numbered
# step, indented under it as `pr_criteria.criterion_lines` writes it.
CRITERIA_TEXT = "\n".join(
    (
        "1. A gift note shows in the export.",
        f"   - test: `pytest {GIFT_TEST}`: passed",
        "2. The note keeps its line breaks.",
        "   1. A note of two lines goes into the export.",
        f"   - test: `pytest {BREAKS_TEST}`: passed",
        "3. The export names each note's order.",
        f"   - test: `pytest {EXPORT_TEST}`: passed",
        "4. An empty note leaves its cell empty.",
        "   - no test: a layout of the export, no topic",
        "5. The board shows the note.",
        "   - no test: a layout of the export, no topic",
    )
)
PARTS = {
    explainer_given.VERDICT: "Green.",
    explainer_given.CHECKS: "Checks: 6 commands passed",
    explainer_given.CRITERIA: CRITERIA_TEXT,
    explainer_given.DECISIONS: "- The note goes in its own column (the lead).",
    explainer_given.HIS: explainer_given.NONE,
    explainer_given.OPEN: explainer_given.GREEN,
}
LINES = lines_of(PARTS)
# The facts of criteria 1 and 2's case: a builder repaired a conflict in the export and its
# test, the checks and every line of the page read as before, and the owner has not looked.
REPAIRED = page_kept.Facts(
    proposed=OLD,
    page=PAGE,
    tip=TIP,
    items_only=False,
    resolution=RESOLUTION,
    rebuilt=(),
    both=(),
    edited=(),
    first_kept=True,
    kept=f"{page_stands.first_line(OLD, ROUND)}\n{LINES}",
    notes_kept=NOTES,
    notes=NOTES,
    lines=LINES,
    reviews=(EARLIER,),
    criteria=CRITERIA,
    look=None,
)
# What every repair makes again or adds, whatever it touched.
ALWAYS = frozenset(("today", "files", "repair"))
# What the rule gives for `REPAIRED`.
KEPT = page_kept.Remade(parts=ALWAYS, criteria=(3,), conflict=(EXPORT, EXPORT_TEST))


def facts(**changed: object) -> page_kept.Facts:
    """The facts of the repair of 412, with the fields `changed` names."""
    return replace(REPAIRED, **changed)


def lines_with(heading: str, old: str, new: str) -> dict[str, object]:
    """The fields of facts whose lines now read `new` for `old` in the part under `heading`
    only."""
    return {"lines": lines_of(PARTS | {heading: PARTS[heading].replace(old, new)})}
