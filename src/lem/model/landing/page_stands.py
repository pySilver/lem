"""Whether the merge page of the tip proposed before stands for the tip now, so that a clean
rebase moves the pull request with its old page and picture and no builder
(`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 1, criteria 1, 3 and 4).

The step `explainer` gathers the facts (`Facts`) and asks `stands` before it names a builder. A
page stands only when each of these holds, and the first that does not is the cause of a new page
(`Fresh`), which the pull request names:

- `no-page`: another tip was proposed, its page is made for it, and its picture reads;
- `tree`: git merges that tip onto origin's base now with no conflict, into exactly the tree of
  the tip now;
- `files`: git's `diff_stat` of the old tip from the base its checks ran on is that of the tip now
  from the base the checks ran on now, since the page's fold of the files is read from that diff,
  and an exact tree does not show a commit of the change that the base took whole;
- `review`: no review attempt came after the page was made, answered or silent, since the newest
  attempt is a builder's input that the lines do not hold: `app/landing/explainer_inputs.owed`
  gives the builder that attempt's review when it answered, and the line that no review gave a
  usable answer when it was silent;
- `no-lines`: Lem kept the lines the old page was made from: the copy `explainer/OLDTIP/lines.md`
  that `lem land explainer --made` writes, trusted only when its first line (`first_line`) names
  the page record's tip and round; for a page of Lem 0.4.31, which keeps no copy, the drafts'
  lines file of the old tip, only when it was not written after the page, since a later round on
  the same tip writes that file again;
- `lines`: those lines are word for word the lines Lem gives a page builder now; the cause names
  the heading of the first part that differs (the verdict, the checks line, a criterion's proof, a
  decision taken for the owner, one he took, what keeps the pull request from green), or None
  when only the title differs;
- `notes`: the notes the old page was made from read as `notes.md` now reads to a person
  (`page_seen.flat`); a page of Lem 0.4.31 kept no notes, and its notes are not compared;
- `look`: neither the old page nor a page of the tip now opens with a look of the owner, since a
  second look opens with what changed since that look, and a copied page does not (the ruling "A
  page with no code", 2026-12-08); but the board server's run at the front of the merge line,
  whose proof of the same change holds and whose new proposal keeps the owner's approval or the
  merge agent's clearance, asks the owner no second question, so no second look opens there
  (`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3).

The rule reads no git and no file. It finds the parts of the lines by their `## ` headings, as
`app/landing/explainer_given.py` writes them, since the model imports no module of `app`.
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
    """What the step `explainer` gathers: the tip proposed before (None when none was), its
    page record and whether its picture reads; whether git's merge of that tip onto origin's
    base now is clean and is the tree of the tip now (`onto`); the landing's reviews; the lines
    Lem gives a page builder now (`explainer_given.text_of`); the text of the kept copy of the
    lines the old page was made from, its first line (`first_line`) and then those lines, or
    None; for a page of Lem 0.4.31, the drafts' lines file of the old tip and its modification
    time (None when there is none); the notes the old page was made from and `notes.md` now
    (None where there is none); git's `diff_stat` of the old tip from its base and of the tip now
    from the base now (None when git gave none); the owner's look a page of the tip now would
    open with (None on a first look); and whether the board server's run at the front of the
    merge line asks, whose proof of the same change holds and whose new proposal was judged to
    keep the owner's approval or the merge agent's clearance (`carries`), so that no second
    question goes to the owner."""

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
