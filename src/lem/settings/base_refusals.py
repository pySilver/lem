"""The refusals of the reader of the team's file (`base.py`), each `settings-base`, each with
the command that repairs it: a read git could not answer, a clone with no record of origin's
default branch where Lem is set up, a default branch whose copies hold no team's file while
another branch holds one, and a base named by the default's file that holds no file or names
another base in its own.
"""

from lem.kernel.errors import Refusal
from lem.settings import places

CODE = "settings-base"
OWN = places.TEAM.as_posix()
# What git names in the line that repairs a repository of another owner.
SAFE = "safe.directory"
REFETCH = "git fetch --refetch origin"
FSCK = "git fsck --full"
SET_HEAD = "git remote set-head origin --auto"
# How the name of origin's copy of a branch opens.
ORIGIN_COPY = "origin/"
# The branches a refusal names of those that hold the file; the rest are counted.
NAMED = 3
AGAIN = "then the command again"


def unread(copy: str, said: str) -> Refusal:
    """The refusal of a read of the team's file as the branch `copy` (`main`, or `origin/main`
    for origin's copy) has it committed that git could not answer: git's words `said` in its
    why, and the repair in its fix."""
    return Refusal(
        CODE,
        f"git cannot read {OWN} as {copy} has it committed, so Lem has no team's settings "
        f"to go by: {said}",
        repair(copy, said),
    )


def repair(copy: str, said: str) -> str:
    """What repairs a read that git could not answer: git's own `safe.directory` line for a
    repository of another owner, else a fetch of every object of origin again, which cannot
    give back what only a local branch's commits that were never pushed hold."""
    line = said.rpartition(" / ")[2]
    if SAFE in line:
        return f"run {line}, as git says, {AGAIN}"
    fix = f"run {REFETCH}, which fetches every object from origin again, {AGAIN}"
    if copy.startswith(ORIGIN_COPY):
        return fix
    return (
        f"{fix}; origin cannot give back what only commits of {copy} that were never "
        f"pushed hold, and {FSCK} lists what is lost"
    )


def listed(branches: tuple[str, ...]) -> str:
    """The branches that hold the file, the first few by name."""
    shown = ", ".join(branches[:NAMED])
    rest = len(branches) - NAMED
    return f"{shown} and {rest} more" if rest > 0 else shown


def no_default(holding: tuple[str, ...]) -> Refusal:
    """The refusal of a clone whose git has no record of origin's default branch, while
    `holding`, branches other than the checked-out one, hold a committed team's file: Lem is
    set up, and it cannot tell which of them is the main branch."""
    return Refusal(
        CODE,
        f"Lem cannot tell the main branch: git has no record of origin's default branch "
        f"(refs/remotes/origin/HEAD), which a repository made with git init and a push lacks "
        f"until its first plain git fetch, and {listed(holding)} hold a committed {OWN}",
        f"run {SET_HEAD} (after git remote add origin URL when there is no origin), "
        f'{AGAIN}; when git answers "Not a valid ref", run git fetch origin first; when it '
        "still answers so, the clone fetches only some branches: run git remote set-branches "
        "--add origin BRANCH, BRANCH as git ls-remote --symref origin HEAD names it, then git "
        f"fetch origin and {SET_HEAD}",
    )


def off_default(default: str, holding: tuple[str, ...]) -> Refusal:
    """The refusal of a default branch `default` neither of whose copies holds a committed
    team's file, while `holding`, branches other than the checked-out one, hold one."""
    return Refusal(
        CODE,
        f"origin's default branch is {default}, and neither {default} nor "
        f"{ORIGIN_COPY}{default} holds a committed {OWN}, while {listed(holding)} hold one",
        f"merge {OWN} into {default}, or run git remote set-head origin BRANCH for the "
        f"branch that holds it, {AGAIN}",
    )


def none_named(start: str, named: str) -> Refusal:
    """The refusal of a base `named` by the file of `start` that holds no team's file."""
    return Refusal(
        CODE,
        f"{start}:{OWN} names {named!r} as branch.base, and {named} holds no {OWN}",
        f"commit {OWN} on {named}, or name the base that holds it in {start}'s file",
    )


def not_itself(start: str, named: str, again: str) -> Refusal:
    """The refusal of a base `named` by the file of `start` whose own file names `again`."""
    return Refusal(
        CODE,
        f"{start}'s file names {named} as the base, and {named}'s file names {again}",
        f'commit branch.base = "{named}" in {OWN} on {named} (or merge {start} into it), '
        f"{AGAIN}",
    )
