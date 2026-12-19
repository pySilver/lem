"""The must-fix of the change, as a review's record lists them under `must`: one entry for each
must-fix that `must_fix` counts, with its place, its title in a few words, what the review found
and, when the review agent gives them, its proposed fix, its risk and the criterion that fix would
change, so that the owner reads each one when the rounds stop and each can be filed as an item.

`read --record` refuses an answered record with no list, a list of another length than the
count, and an entry whose title gives no file name for its item, as it refuses one with no `bar`
(`review_form.bar_refused`); the fix asks the review agent to write the list from its own file,
`reviews/review-N.md`, and no new review runs. A silent attempt found nothing and needs no list.

Each must-fix gets a finding `mA.N`, by the attempt and its place, where a defect outside the
change is `rA.N` (`review_outside.number`): another letter, so that no id of the one meets an id
of the other, and a later filing finds an item again by it.
"""

from typing import TYPE_CHECKING, Annotated

import msgspec

from lem.kernel.errors import Refusal
from lem.model.landing.bar import Line
from lem.model.landing.item_names import slug_of
from lem.records.base import Frozen
from lem.records.landing.review import Finding

if TYPE_CHECKING:
    from lem.model.landing.review_said import Said

# A text with a word in it: a run (`what`) may hold several lines, and one line is `bar.Line`.
type Text = Annotated[str, msgspec.Meta(pattern=r"\S")]

# An answered record with no list, a list that is not of the count, and an entry whose title
# gives no file name for its item.
NO_LIST = (
    "the record gives no `must`: an answered review lists each must-fix it counts, and `[]` "
    "says that it counts none"
)
COUNT = (
    "the record counts {0} must-fix in `must_fix` and lists {1} in `must`: each must-fix it "
    "counts is one entry of the list"
)
TITLE = 'the title of the must-fix {0} ("{1}") has no word for a file name'
FIX = (
    'write "must" into the record from reviews/review-{0}.md, the review\'s own file: one '
    '{{"where": FILE or FILE:SYMBOL, "title": A FEW WORDS, "what": WHAT IT FOUND}} for each '
    'must-fix it names, as many as `must_fix` counts, or "must": [] for none; no new review '
    "runs"
)


class Must(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """One must-fix of the change: its place (the file, or `file:symbol`), its title in a few
    words, what the review found, and the review agent's offer when it gives one: the proposed
    fix, its risk, and the approved criterion that fix would change. A review of the release
    before writes no offer."""

    where: Line
    title: Line
    what: Text
    fix: Line | None = None
    risk: Line | None = None
    changes_criterion: Annotated[int, msgspec.Meta(ge=1)] | None = None


def number(said: Said, place: int) -> str:
    """The number of the must-fix at `place` (from 1) of the attempt's list: `m2.1`, where a
    defect outside the change is `r2.1`."""
    return f"m{said.attempt}.{place}"


def findings(said: Said) -> tuple[Finding, ...]:
    """Each must-fix of the change as a finding of its number, with the review agent's offer
    for it. A must-fix is over the bar, so an item filed for it is `worth: later`."""
    return tuple(
        Finding(
            id=number(said, place),
            level="must-fix",
            where=found.where,
            title=found.title,
            what=found.what,
            against="over",
            fix=found.fix,
            risk=found.risk,
            changes_criterion=found.changes_criterion,
        )
        for place, found in enumerate(said.must or (), 1)
    )


def refused(said: Said) -> Refusal | None:
    """Why the record's list of the must-fix it counts is not one to take: none given in an
    answer, a list longer or shorter than `must_fix`, or a title that gives no file name for the
    item a must-fix may be filed as. None for a silent attempt with no list."""
    fix = FIX.format(said.attempt)
    if said.must is None:
        return Refusal("must", NO_LIST, fix) if said.answered else None
    if len(said.must) != said.must_fix:
        return Refusal("must", COUNT.format(said.must_fix, len(said.must)), fix)
    for place, found in enumerate(said.must, 1):
        if not slug_of(found.title):
            return Refusal("must", TITLE.format(number(said, place), found.title), fix)
    return None
