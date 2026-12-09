"""The owner's last look for the page of a new tip, as `lem land explainer` gives it to the page's
builder while the landing prepares (`explainer_round.py`, `model/landing/last_look.py`): the
newest look of another tip in the task's folder (`explainer_looks.py`), with the `git range-diff`
command from it to the new tip on the base the landing's checks ran on, `--remerge-diff` when a
range holds a merge commit; or the line that says what changed cannot be shown, when the look's
commit or its base is no longer in the repository; or nothing on a first look.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.landing import explainer_looks
from lem.model.landing import explainer, last_look
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import GitFacts
    from lem.records.landing.explainer import Look
    from lem.records.record import Record


@dataclass(frozen=True, slots=True)
class Repository:
    """Git, and the worktree where it reads the commits."""

    git: GitFacts
    worktree: Path

    def holds(self, sha: str) -> bool:
        """Whether the commit `sha` is in the repository."""
        return self.git.tip(self.worktree, sha) is not None

    def merges(self, start: str, end: str) -> bool:
        """Whether the range `start..end` holds a merge commit (`git rev-list --merges`)."""
        commits = self.git.commits(self.worktree, start, end)
        return any(len(commit.parents) > 1 for commit in commits)


def of_record(
    repository: Repository, folder: Path, tip: str | None, record: Record
) -> last_look.Since | None:
    """His last look for the page of the worktree's tip `tip` of the task of `record`, on the
    base the landing's checks ran on (`since`); None while the worktree has no tip."""
    if tip is None:
        return None
    checked = (record.landing or Landing()).checked
    return since(repository, folder, tip, checked.base if checked else None)


def since(
    repository: Repository, folder: Path, tip: str, base: str | None
) -> last_look.Since | None:
    """His last look for the page of `tip` on the base `base` in the task's folder `folder`,
    with the `git range-diff` command from it, or the line that says why what changed cannot be
    shown; None on a first look."""
    found = last_look.last(explainer_looks.kept(folder), tip)
    if found is None:
        return None
    old = found.look
    page = explainer_looks.looks_folder(folder) / found.name / explainer.PAGE
    shown, cannot = compared(repository, old, tip, base)
    return last_look.Since(
        look=found.name,
        tip=old.tip,
        base=old.base,
        page=str(page),
        range=shown,
        gone=cannot,
    )


def compared(
    repository: Repository, old: Look, tip: str, base: str | None
) -> tuple[str | None, str | None]:
    """The command from the look `old` to `tip` on `base`, or the line that says why it cannot
    be shown, each None when the other is given."""
    lost = gone(repository, old)
    if lost is not None:
        return None, lost
    if base is None:
        return None, last_look.cannot(old, last_look.UNCHECKED)
    before = repository.merges(old.base, old.tip)
    merges = before or repository.merges(base, tip)
    return last_look.range_of(old, base, tip, merges=merges), None


def gone(repository: Repository, old: Look) -> str | None:
    """The line that says the commit of the look `old`, or its base, is no longer in the
    repository; None while both are there."""
    if not repository.holds(old.tip):
        what = "that commit"
    elif not repository.holds(old.base):
        what = f"its base {last_look.short(old.base)}"
    else:
        return None
    return last_look.cannot(old, last_look.GONE.format(what=what))
