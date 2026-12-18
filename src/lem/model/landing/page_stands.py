"""A clean rebase can keep a merge page and picture. `Fresh` gives the first reason it cannot.
Check that the old page and picture read and git's clean merge gives this tree. Compare diff
stats too, since the base can take a commit whole. Even a silent later review changes the
builder's inputs.

Match saved lines by tip and round, then text by heading. Trust an older draft only if no later
write replaced it. Compare saved notes as a person reads them (`page_seen.flat`). A second look
needs a new page to show what changed. The front run that keeps the same authority asks no
second question.
"""

import re
from itertools import zip_longest
from typing import Protocol

from lem.model.landing import page_seen
from lem.records.base import Frozen, Moment
from lem.records.landing.explainer import Page
from lem.records.landing.review import Reviewed

# A part of the lines, by its heading (None for the title above the first heading), and its text.
type Part = tuple[str | None, str]

FIRST = "# The lines of the page of {0}, made in round {1}"
# A heading of a part of the lines, as `explainer_given` writes each one.
HEADING = re.compile(r"^(## .*)$", re.MULTILINE)


class Diff(Protocol):
    """What the rule reads of git's `diff_stat` (`ports/git_facts.DiffStat`): the paths, and the
    lines added and removed."""

    @property
    def paths(self) -> tuple[str, ...]:
        """The paths the diff changes."""
        ...

    @property
    def added(self) -> int:
        """The lines it adds."""
        ...

    @property
    def removed(self) -> int:
        """The lines it removes."""
        ...


class Facts(Frozen, frozen=True, kw_only=True):
    """The previous page, git's merge and diff stats, and the inputs the builder would see now.
    `carries` lets the server keep a page at the front when the change and authority stand,
    since the owner gets no second question.
    """

    proposed: str | None
    page: Page | None
    picture: bool
    onto: bool
    reviews: tuple[Reviewed, ...]
    lines: str
    kept: str | None
    drafted: str | None
    drafted_at: Moment | None
    notes_kept: str | None
    notes: str | None
    diff_before: Diff | None
    diff_now: Diff | None
    look: str | None
    carries: bool = False


class Fresh(Frozen, frozen=True, kw_only=True):
    """Why no page stands and an agent makes a new one: the key of the cause (`no-page`, `tree`,
    `files`, `review`, `no-lines`, `lines`, `notes` or `look`, the module's list), and for
    `lines` the heading of the first part of the lines that differs (None for every other cause,
    and when only the title differs)."""

    cause: str
    part: str | None = None


def first_line(tip: str, made_in: int) -> str:
    """The first line of the kept copy of the lines of the page of `tip` made in the landing's
    round `made_in`."""
    return FIRST.format(tip, made_in)


def stands(facts: Facts) -> str | Fresh:
    """The tip proposed before, when its page and picture stand for the tip now; else why an
    agent makes a new page, by the first test of the module's list that fails."""
    page = facts.page
    if facts.proposed is None or page is None or not facts.picture:
        return Fresh(cause="no-page")
    if not page.made or page.tip != facts.proposed:
        return Fresh(cause="no-page")
    for test in (rebased, reviewed, told, noted, looked):
        fresh = test(facts, page)
        if fresh is not None:
            return fresh
    return page.tip


def rebased(facts: Facts, _page: Page) -> Fresh | None:
    """Why the rebase changed the change: a conflict or another tree, or other diff counts."""
    if not facts.onto:
        return Fresh(cause="tree")
    if not same_diff(facts.diff_before, facts.diff_now):
        return Fresh(cause="files")
    return None


def same_diff(before: Diff | None, now: Diff | None) -> bool:
    """Whether git gave both diffs and they change the same paths by the same lines."""
    if before is None or now is None:
        return False
    counted = (before.paths, before.added, before.removed)
    return counted == (now.paths, now.added, now.removed)


def reviewed(facts: Facts, page: Page) -> Fresh | None:
    """`review` when a review attempt came after the page was made, answered or not, since a
    builder now gets the newest attempt whatever its answer (`explainer_inputs.owed`)."""
    after = any(found.at > page.at for found in facts.reviews)
    return Fresh(cause="review") if after else None


def told(facts: Facts, page: Page) -> Fresh | None:
    """`no-lines` when Lem kept no lines it can trust for the page, `lines` with the first part
    that differs when they are not the lines now."""
    before = lines_of(facts, page)
    if before is None:
        return Fresh(cause="no-lines")
    if before == facts.lines:
        return None
    return Fresh(cause="lines", part=first_part(before, facts.lines))


def lines_of(facts: Facts, page: Page) -> str | None:
    """The lines the page was made from: the kept copy when its first line names the page's tip
    and round; with no copy, the drafts of Lem 0.4.31 when they were not written after the page;
    else None."""
    if facts.kept is not None:
        head, _, rest = facts.kept.partition("\n")
        if page.round is None or head != first_line(page.tip, page.round):
            return None
        return rest
    if facts.drafted_at is None or facts.drafted_at > page.at:
        return None
    return facts.drafted


def first_part(before: str, now: str) -> str | None:
    """The heading of the first part of the lines `now` that differs from those of `before`,
    the heading of `before` where `now` has no part left, None for the title."""
    pairs = zip_longest(parts_of(before), parts_of(now))
    for old, new in pairs:
        if old != new:
            return (new or old)[0]
    return None


def parts_of(text: str) -> tuple[Part, ...]:
    """The parts of the lines `text`: the title above the first heading, then each heading
    with its text."""
    title, *rest = HEADING.split(text)
    headings = rest[::2]
    headed = zip(headings, rest[1::2], strict=True)
    return ((None, title), *headed)


def noted(facts: Facts, _page: Page) -> Fresh | None:
    """`notes` when the notes the old page was made from read otherwise than the notes now; no
    test for a page of Lem 0.4.31, which kept no copy of its lines and none of its notes."""
    if facts.kept is None:
        return None
    if flat_of(facts.notes_kept) == flat_of(facts.notes):
        return None
    return Fresh(cause="notes")


def flat_of(notes: str | None) -> str | None:
    """The notes as a person reads them, None where there are none."""
    return None if notes is None else page_seen.flat(notes)


def looked(facts: Facts, page: Page) -> Fresh | None:
    """`look` when the old page opened with a look of the owner, or a page of the tip now would;
    never for the server's run whose authority carries (`carries`), which asks the owner no
    second question, so that no second look opens."""
    if facts.carries or (page.since is None and facts.look is None):
        return None
    return Fresh(cause="look")
