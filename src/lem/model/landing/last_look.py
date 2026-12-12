"""His last look at a task's merge page (criteria 3 to 5 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`): which look the page of a new tip
opens with, and how its builder sees what changed since it.

A look is written once, when his merge question goes with the page (`records/landing/explainer.py`,
`Look`), in a folder of its own under `explainer/looks/`, named by its moment, beside a copy of the
page he got. His last look for the page of a tip is the newest look of another tip: a page made for
an earlier commit that no question carried has no look, so it is never his last look, and a look of
the tip now is the page he already has.

The builder compares the task's own commits across a rebase with each look's own base, by
`git range-diff OLD_BASE..OLD_TIP NEW_BASE..NEW_TIP`, which leaves merge commits out by default.
When the old or the new range holds a merge commit, whose conflict repair may live only in that
merge, the command adds `--remerge-diff`, which shows a merge commit by what its resolution changed
(git 2.55.0, 2026-12-09: a feature commit and a conflicted base merge gave one line by default and
two with the flag). When the commit of the last look, or its base, is no longer in the repository,
the builder gets one line that says so in place of the command.
"""

from datetime import UTC
from typing import TYPE_CHECKING

from lem.records.base import Frozen
from lem.records.landing.explainer import Look

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.base import Moment

# The folder of the looks under the task's `explainer/` folder, and the record of each look.
LOOKS = "looks"
LOOK = "look.json"
# The name of a look's folder: its moment in UTC, to the microsecond, so that the names sort as
# the moments do.
STAMP = "%Y%m%dT%H%M%S%fZ"
SHORT = 7
CANNOT = "Lem cannot show what changed since your last look at {tip}: {why}"
GONE = "{what} is no longer in the repository"
UNCHECKED = "the base this proposal's checks ran on is not on record"


class Kept(Frozen, frozen=True, kw_only=True):
    """A look on record, with the name of its folder under `explainer/looks/`."""

    name: str
    look: Look


class Since(Frozen, frozen=True, kw_only=True):
    """The last look the page of a new tip opens with: the name of its folder, its tip, its
    base, the path of its copy of the page he got, and the `git range-diff` command from it to
    the new tip; or, when that cannot be shown, the line that says why (`gone`) in place of the
    command."""

    look: str
    tip: str
    base: str
    page: str
    range: str | None = None
    gone: str | None = None

    def told(self) -> str:
        """What the page's builder reads of the last look: its tip, its base and its copy of
        the page he got, then the command that shows what changed since it, or the line the page
        opens with in its place."""
        look = (
            f"The owner's last look was at {self.tip} on the base {self.base}, with the page "
            f"{self.page}"
        )
        if self.gone is not None:
            return f"{look}; the page opens with this line: {self.gone}."
        return (
            f"{look}; the page opens with what changed since then, as {self.range} shows it, "
            "and what the base brought in."
        )


def name_of(at: Moment) -> str:
    """The name of the folder of a look taken at `at`."""
    return at.astimezone(UTC).strftime(STAMP)


def last(kept: Iterable[Kept], tip: str) -> Kept | None:
    """His last look for the page of `tip`: the newest look of another tip, by the name of its
    folder, which sorts as the moments do; None on a first look."""
    older = (one for one in kept if one.look.tip != tip)
    return max(older, key=lambda one: one.name, default=None)


def short(sha: str) -> str:
    """The short form of the commit `sha`, as the owner reads it."""
    return sha[:SHORT]


def range_of(old: Look, base: str, tip: str, *, merges: bool) -> str:
    """The `git range-diff` command from the look `old` to the tip `tip` on the base `base`,
    with `--remerge-diff` when either range holds a merge commit (`merges`)."""
    flag = " --remerge-diff" if merges else ""
    return f"git range-diff{flag} {old.base}..{old.tip} {base}..{tip}"


def cannot(old: Look, why: str) -> str:
    """The line that says what changed since `old` cannot be shown, and `why`."""
    return CANNOT.format(tip=short(old.tip), why=why)
