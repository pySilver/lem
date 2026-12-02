"""Where the change lowers the bar, the review's word on it, and the change's size for the
review (`land.check_bar`, `shebang_kinds` and the size of `land.checks_body` on `main`; the rule
is `model/landing/bar.py`).

A run of the checks writes its bar again, and the review's word on each mark goes with it while
the newest answered review covers the run's tip by the review step's own rule
(`review_cover.covers`): the tip it read, the tip a clean rebase carried it to, or the items
`file` committed after either. The word is the one the review attempt keeps (`Reviewed.lowered`),
else, for a review of the release before, the one the run's `Checked` before kept.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import checks_diff
from lem.model.landing import bar, carry, review_cover
from lem.records.landing.checks import ChangeSize, Lowered
from lem.records.landing.review import Named

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.records.landing.record import Landing

# How many changed lines one reader takes as one piece; a larger change is read task by task,
# in the plan's own cuts. A guess (2026-11-15), not a measurement (`READ_AT` on `main`).
READ_AT = 800
type Paths = tuple[str, ...]
# The review's word on each file whose bar the change lowers, by the file.
type Words = dict[str, Named]


def plan_of(context: frame.Context) -> tuple[str, str]:
    """The plan's file and its text; the fast track has none, and gives no reason."""
    plan = context.record.task.plan
    if plan is None:
        return "", ""
    return plan.path, (context.worktree / plan.path).read_text(encoding="utf-8")


def kinds_of(worktree: Path, tip: str, files: Paths) -> dict[str, str]:
    """Each changed file with the suffix whose marks a file with no suffix is read with, from
    the interpreter its first line names, else "": one read of git for each such file."""
    found = dict.fromkeys(files, "")
    for name in files:
        if Path(name).suffix:
            continue
        found[name] = bar.shebang_suffix(checks_diff.first_line(worktree, tip, name))
    return found


def lowered_of(context: frame.Context, base: str, tip: str) -> bar.BarRead:
    """Where the change lowers the bar, each with the reason the plan gives for that file."""
    worktree = context.worktree
    where, text = plan_of(context)
    diff = checks_diff.diff(worktree, base, tip)
    kinds = kinds_of(worktree, tip, checks_diff.paths(worktree, base, tip))
    return bar.bar_of(
        diff, checks_diff.rows(worktree, base, tip), text, kinds, where=where
    )


def words_of(started: frame.Context) -> Words:
    """The review's word on each file whose bar the change lowers, read on the record and the
    world the run started from (`started`), while the newest answered review of the change
    covers the tip of that world (`review_cover.covers`); none otherwise."""
    landing = started.record.landing
    review = None if landing is None else carry.newest(landing)
    if landing is None or review is None:
        return {}
    if not review_cover.covers(review, landing, started.world):
        return {}
    return kept_words(landing)


def kept_words(landing: Landing) -> Words:
    """Each answered review's word in their order, a later one over an earlier one, as
    `review_changes.lowered` keeps them, over the word the `Checked` of `landing` gives a
    file: a review of the release before kept its word there alone, with no verdict."""
    checked = landing.checked
    before = () if checked is None else checked.lowered
    words = {
        one.path: Named(name=one.path, why=one.reviewer, holds=one.holds)
        for one in before
        if one.reviewer
    }
    for attempt in landing.reviews:
        if attempt.answered:
            words.update((named.name, named) for named in attempt.lowered)
    return words


def kept_marks(found: bar.BarRead, words: Words) -> tuple[Lowered, ...]:
    """The lowered bar as the record keeps it, each mark with the review's word on its file
    in `words` (`words_of`): its sentence and whether the reason holds."""
    return tuple(
        Lowered(
            path=mark.path,
            how=mark.what,
            reason=mark.reason,
            reviewer=words[mark.path].why if mark.path in words else None,
            holds=words[mark.path].holds if mark.path in words else None,
        )
        for mark in found.lowered
    )


def size_of(context: frame.Context, base: str, tip: str) -> ChangeSize:
    """The change's size, in files and changed lines, for the review."""
    stat = context.ports.git.diff_stat(context.worktree, base, tip)
    lines = stat.added + stat.removed
    return ChangeSize(files=len(stat.paths), lines=lines, in_parts=lines > READ_AT)
