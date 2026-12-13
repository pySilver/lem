"""After a builder's repair of a conflict, which parts of the merge page of the tip proposed before
its builder makes again, or why it makes the whole page
(`docs/plans/2026-12-12-repair-page-keeps-what-did-not-change.md`, task 1, criteria 2 and 4).

The step `explainer` asks it when no page stands (`page_stands.py`). The builder makes the whole
page (`Whole`) for the first of these causes that holds:

- `no-page`: no tip was proposed before, or its page was not made for it;
- `no-resolution`: the landing has no resolution of a conflict, or one that is no repair of the
  tip proposed before: its tip before is another, or its tip after is still its tip before (a
  resolution that waits), as `model/landing/resolution.tip_carries` asks;
- `later-commit`: the tip now is not the resolution's tip after, and more than commits of filed
  items joins the two (a fix of a review of the repair), since neither the old page nor the
  repair's files tell that commit;
- `rebuilt`: no conflict file is left (below), so the resolution is Lem's rebuild of its built
  files, and no builder repaired anything;
- `no-lines`: Lem kept no lines it can trust for the old page: only its own kept copy
  (`explainer/OLDTIP/lines.md`) counts, when its first line (`page_stands.first_line`) names the
  page record's tip and round; never the drafts of Lem 0.4.31, which `page_stands.lines_of` takes
  for a page that stands, since a kept part is copied beside parts made from new inputs; and for
  a copy of a page, only when the page it was first made from (`Page.first()`) has its own kept
  copy too, since a copy of a page of Lem 0.4.31 keeps the notes of the moment of the copy.

Else it gives the parts to make again (`Remade`), by their keys:

- `verdict` and `checks`: when their part of the lines differs from the kept copy's;
- `decisions`: when the part of the decisions taken for the owner or of those he took differs, or
  the notes read otherwise (`page_seen.flat`), since the builder copies the notes' decisions;
- `open`: when the part of what keeps the pull request from green differs, the notes read
  otherwise, or a review attempt came after the old page, answered or silent;
- `since`: when a page now opens with a look of the owner;
- `today`, `files` and `repair`: always, since the fold of the files is read from the diff that a
  repair changes, no record ties Today and After to a file, and the part on the repair is new;

and each criterion to make again, by its number: one whose block of the part of the criteria
differs (a block starts at a line that begins with its number, `N. `, as
`app/landing/pr_criteria.criterion_lines` writes it, so an indented step of its case is a line of
its block), one that only one side has, and one with a test of a touched file, since a proof line
names the command and its outcome and no file, and a repair of the test's own file leaves it word
for word the same.

Two lists of files: the conflict files are the resolution's, less each file Lem rebuilt in the
move that made it and each written beside one (`app/landing/pr_rebuilt.by_lem`), and they are what
the part on the repair and the pull request's line name; the touched files add each path that both
the change and the base touched since the old proposal, which a stop of a later commit that cancels
out at the tip leaves out of the resolution, and each path the builder's repair changed beyond
git's stops (a test file it edited so that the checks pass), and they serve only to make a proof
again.

The rule reads no git and no file. It holds the headings of the parts of the lines, which
`app/landing/explainer_given.py` writes, since the model imports no module of `app`.
"""

import re
from types import MappingProxyType

from lem.model.landing import page_stands
from lem.records.base import Frozen
from lem.records.criterion import Criterion
from lem.records.landing.explainer import Page
from lem.records.landing.review import Reviewed
from lem.records.landing.start import Rebuilt, Resolution

# The headings of the parts of the lines Lem gives a page builder, which `explainer_given` writes.
VERDICT = "## The verdict, word for word"
CHECKS = "## The checks, word for word"
CRITERIA = "## Each criterion and what proves it"
DECISIONS = "## Each decision taken for the owner"
HIS = "## Each decision the owner took"
OPEN = "## What keeps the pull request from green"
# The keys of the parts of the page to make again.
SINCE_PART = "since"
DECISIONS_PART = "decisions"
OPEN_PART = "open"
ALWAYS = frozenset(("today", "files", "repair"))
# Each part that a part of the lines tells, by the headings of its parts.
TOLD = MappingProxyType(
    {
        "verdict": (VERDICT,),
        "checks": (CHECKS,),
        DECISIONS_PART: (DECISIONS, HIS),
        OPEN_PART: (OPEN,),
    }
)
# A criterion's first line, and the place before each one, at the start of a line.
NUMBERED = re.compile(r"(\d+)\. ")
BLOCKS = re.compile(r"^(?=\d+\. )", re.MULTILINE)


class Facts(Frozen, frozen=True, kw_only=True):
    """What the step `explainer` gathers: the tip proposed before (None when none was) and its page
    record; the tip now, and whether only commits that add filed items join the resolution's tip
    after to it (`World.items_from`); the landing's resolution of a conflict (None when there is
    none) and the rebuilds of the move that made it (`Based.rebuilt` of the move whose tip is its
    tip after, never `Landing.rebuilt`); each path that both the change and the base touched since
    the old proposal, and each path the builder's repair changed beyond git's stops, which the
    base's diff does not name; whether the page the old page was first made from has its own kept
    copy; the text of the kept copy of the lines the old page was made from, its first line
    (`page_stands.first_line`) and then those lines, or None; the notes the old page was made from
    and `notes.md` now (None where there are none); the lines Lem gives a page builder now
    (`explainer_given.text_of`); the landing's reviews; the task's criteria with the files of each
    test; and the owner's look a page now opens with (None on a first look)."""

    proposed: str | None
    page: Page | None
    tip: str
    items_only: bool
    resolution: Resolution | None
    rebuilt: tuple[Rebuilt, ...]
    both: tuple[str, ...]
    edited: tuple[str, ...]
    first_kept: bool
    kept: str | None
    notes_kept: str | None
    notes: str | None
    lines: str
    reviews: tuple[Reviewed, ...]
    criteria: tuple[Criterion, ...]
    look: str | None


class Remade(Frozen, frozen=True, kw_only=True):
    """The parts of the page to make again, by their keys (the module's list); the numbers of the
    criteria to make again, in ascending order; and the conflict files, in the order of the
    resolution."""

    parts: frozenset[str]
    criteria: tuple[int, ...]
    conflict: tuple[str, ...]


class Whole(Frozen, frozen=True, kw_only=True):
    """Why the builder makes the whole page: the key of the cause (`no-page`, `no-resolution`,
    `later-commit`, `rebuilt` or `no-lines`, the module's list; or `no-markdown`, which the step
    `explainer` gives when the old page has no Markdown version,
    `app/landing/explainer_repaired.py`)."""

    cause: str


def remade(facts: Facts) -> Remade | Whole:
    """The parts of the old page to make again after a builder's repair of a conflict, or why
    the builder makes the whole page, by the first cause of the module's list that holds."""
    page = made_page(facts)
    if page is None:
        return Whole(cause="no-page")
    resolution = repair_of(facts)
    if resolution is None:
        return Whole(cause="no-resolution")
    cause = after_repair(facts, resolution)
    if cause is not None:
        return Whole(cause=cause)
    before = kept_lines(facts, page)
    if before is None:
        return Whole(cause="no-lines")
    return touched(facts, page, resolution, before)


def made_page(facts: Facts) -> Page | None:
    """The page of the tip proposed before, when a builder made it for that tip."""
    page = facts.page
    if page is None or not page.made:
        return None
    return page if page.tip == facts.proposed else None


def repair_of(facts: Facts) -> Resolution | None:
    """The landing's resolution, when it repaired the tip proposed before and does not wait."""
    resolution = facts.resolution
    if resolution is None or resolution.before != facts.proposed:
        return None
    return None if resolution.after == resolution.before else resolution


def after_repair(facts: Facts, resolution: Resolution) -> str | None:
    """`later-commit` when a commit that is not a filed item came after the repair, `rebuilt`
    when only Lem's rebuilds are left of the resolution's files, else None."""
    if facts.tip != resolution.after and not facts.items_only:
        return "later-commit"
    if not conflict_of(resolution, facts.rebuilt):
        return "rebuilt"
    return None


def conflict_of(
    resolution: Resolution, rebuilt: tuple[Rebuilt, ...]
) -> tuple[str, ...]:
    """The resolution's files, less each Lem rebuilt or wrote beside one, in their order."""
    by_lem = frozenset(one.path for one in rebuilt)
    return tuple(path for path in resolution.files if path not in by_lem)


def kept_lines(facts: Facts, page: Page) -> str | None:
    """The lines the page was made from, from its own kept copy when its first line names the
    page's tip and round, and for a copy of a page only when its first page kept its copy too;
    else None."""
    if facts.kept is None or page.round is None:
        return None
    if page.copied_from is not None and not facts.first_kept:
        return None
    head, _, rest = facts.kept.partition("\n")
    return rest if head == page_stands.first_line(page.tip, page.round) else None


def touched(facts: Facts, page: Page, resolution: Resolution, before: str) -> Remade:
    """The parts and the criteria to make again after the repair `resolution`, from the lines
    `before` the page was made from, and the conflict files."""
    conflict = conflict_of(resolution, facts.rebuilt)
    files = frozenset((*conflict, *facts.both, *facts.edited))
    criteria = criteria_of(facts, before, files)
    return Remade(parts=told(facts, page, before), criteria=criteria, conflict=conflict)


def told(facts: Facts, page: Page, before: str) -> frozenset[str]:
    """The parts to make again: those whose parts of the lines differ from `before`, those
    that came after the page, and the ones made again always."""
    old = dict(page_stands.parts_of(before))
    now = dict(page_stands.parts_of(facts.lines))
    differ = frozenset(
        key
        for key, headings in TOLD.items()
        if any(old.get(heading) != now.get(heading) for heading in headings)
    )
    return ALWAYS | differ | since_page(facts, page)


def since_page(facts: Facts, page: Page) -> frozenset[str]:
    """The parts that the notes, a review attempt after the page or a look of the owner now
    make again."""
    noted = page_stands.flat_of(facts.notes_kept) != page_stands.flat_of(facts.notes)
    reviewed = any(found.at > page.at for found in facts.reviews)
    looked = facts.look is not None
    return frozenset(
        (
            *((DECISIONS_PART, OPEN_PART) if noted else ()),
            *((OPEN_PART,) if reviewed else ()),
            *((SINCE_PART,) if looked else ()),
        )
    )


def criteria_of(facts: Facts, before: str, files: frozenset[str]) -> tuple[int, ...]:
    """The numbers of the criteria to make again: each whose block differs from `before`, or
    that only one side has, and each with a test of a file of `files`, the touched files, in
    ascending order."""
    old = blocks_of(before)
    now = blocks_of(facts.lines)
    differ = {
        number
        for number in old.keys() | now.keys()
        if old.get(number) != now.get(number)
    }
    tested = {found.number for found in facts.criteria if tested_files(found) & files}
    return tuple(sorted(differ | tested))


def blocks_of(lines: str) -> dict[int, tuple[str, ...]]:
    """The blocks of the part of the criteria of the lines `lines` by their criterion's number,
    each from its first line to the next criterion's, with no white space at its end; a number
    that two criteria share (the parts of a feature) keeps both blocks, in their order."""
    grouped: dict[int, tuple[str, ...]] = {}
    text = dict(page_stands.parts_of(lines)).get(CRITERIA, "")
    for block in BLOCKS.split(text):
        first = NUMBERED.match(block)
        if first is not None:
            number = int(first[1])
            grouped[number] = (*grouped.get(number, ()), block.rstrip())
    return grouped


def tested_files(criterion: Criterion) -> frozenset[str]:
    """The files that the tests of `criterion` run."""
    return frozenset(path for test in criterion.tests for path in test.files)
