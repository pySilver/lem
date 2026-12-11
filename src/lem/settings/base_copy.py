"""The newer copy of a branch's committed team's file: of the local branch
(`refs/heads/BRANCH`) and origin's copy of it (`refs/remotes/origin/BRANCH`), the one that holds
the other, and the local one when they diverge, by the rule of the cast's `ordered`
(`addons/cast/refs.py`), but not by its code, which takes any failure of git for "not there".

A ref is absent only when git says so; their ancestry comes from `merge_base`, whose exit 1 is
"no common commit" and which raises above it. Every other failure of git is refused as
`settings-base`, with git's words, for whichever copy it reads (`base_refusals.unread`).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.ports.faults import Unanswered
from lem.settings.base_refusals import ORIGIN_COPY, OWN, unread

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import GitFacts

HEADS = "refs/heads/"
FETCHED = "refs/remotes/origin/"
# The digits of a commit that a name shows.
SHORT = 9
# A copy's commit, None when it is not there.
type Tip = str | None


@dataclass(frozen=True, kw_only=True, slots=True)
class Copy:
    """One copy of a branch's committed team's file: the branch, the copy git read (`main`,
    or `origin/main`), its commit and the file's text."""

    branch: str
    copy: str
    commit: str
    body: bytes

    @property
    def local(self) -> bool:
        """Whether the copy is the local branch's, not origin's."""
        return self.copy == self.branch

    @property
    def name(self) -> str:
        """Its name, as `from` gives it: `BRANCH@COMMIT:.lem/settings.toml`, with `origin/`
        before the branch for origin's copy."""
        short = self.commit[:SHORT]
        return f"{self.copy}@{short}:{OWN}"


def newest(checkout: Path, branch: str, git: GitFacts) -> Copy | None:
    """The team's file of the newer copy of `branch`; None when neither copy is there, or the
    newer one holds no file."""
    local = tip_of(checkout, branch, git)
    remote = tip_of(checkout, f"{ORIGIN_COPY}{branch}", git)
    if newer_is_local(checkout, branch, (local, remote), git):
        copy, commit = branch, local
    else:
        copy, commit = f"{ORIGIN_COPY}{branch}", remote
    if commit is None:
        return None
    body = shown(checkout, commit, copy, git)
    if body is None:
        return None
    return Copy(branch=branch, copy=copy, commit=commit, body=body)


def tip_of(checkout: Path, copy: str, git: GitFacts) -> str | None:
    """The commit of the copy `copy` of a branch (`main`, or `origin/main` for origin's); None
    only when git says it is not there."""
    ref = f"{HEADS}{copy}"
    if copy.startswith(ORIGIN_COPY):
        ref = f"{FETCHED}{copy.removeprefix(ORIGIN_COPY)}"
    try:
        return git.ref_of(checkout, ref)
    except Unanswered as failed:
        raise unread(copy, failed.said) from failed


def newer_is_local(
    checkout: Path, branch: str, tips: tuple[Tip, Tip], git: GitFacts
) -> bool:
    """Whether the local copy of the two `tips` (local, origin's) is the newer: the one that
    is there alone, the one that holds the other, the local one when they diverge."""
    local, remote = tips
    if remote is None or local == remote:
        return True
    if local is None:
        return False
    try:
        common = git.merge_base(checkout, local, remote)
    except Unanswered as failed:
        raise unread(branch, failed.said) from failed
    return common != local


def shown(checkout: Path, commit: str, copy: str, git: GitFacts) -> bytes | None:
    """The team's file as `commit` of the branch `copy` has it; None when the commit holds no
    file; refused when git cannot read it, since no other text stands in for it."""
    try:
        return git.show(checkout, commit, OWN)
    except Unanswered as failed:
        raise unread(copy, failed.said) from failed
