"""Which text of the team's file counts: the main checkout's working tree while it is on the
base branch, else the base branch's newest commit.

The developer's own edit in the main checkout is his act, and counts at once. Another branch
checked out there is no rule for the tasks that run (audit M-F5, 2026-11-17: `gh pr checkout 57`
in the main checkout changed `branch.land` and the topics for every task), so then the file is
read as the base has it, through the `Git` port's `show`. The base is the one the committed file
names, read first from origin's default branch, so that a branch checked out there cannot name
itself the base (`project.committed_settings` on `main`). Before any commit of the base holds the
file (an onboarding), the working tree's counts. A read that git cannot answer (a lost object,
a repository git refuses as another owner's) is refused as `settings-base`, with git's words and
the command that repairs it, and never gives the working tree's file in its place. The branch
the checkout is on and origin's default branch are read from the files git keeps, with no git
started, since every command reads the settings.
"""

import os
import re
import tomllib
from typing import TYPE_CHECKING

from lem.adapters.git_cli import GitCli
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.settings import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import GitFacts

REF = "ref: refs/heads/"
ORIGIN = "ref: refs/remotes/origin/"
OWN = places.TEAM.as_posix()
HEADS = "refs/heads/"
# What git names in the line that repairs a repository of another owner.
SAFE = "safe.directory"
REFETCH = "git fetch --refetch origin"
FSCK = "git fsck --full"
# How the name of origin's copy of a branch opens.
ORIGIN_COPY = "origin/"
# The digits of a commit that a name shows.
SHORT = 9
# The name of the base's committed file: BASE@COMMIT:.lem/settings.toml.
READ_FROM = re.compile(rf"(\S+)@[0-9a-f]*:{re.escape(OWN)}")


def symbolic(path: Path, prefix: str) -> str | None:
    """The branch a symbolic ref file names after `prefix`; None when it names none."""
    try:
        said = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return said.removeprefix(prefix) if said.startswith(prefix) else None


def named_base(body: bytes | None) -> str | None:
    """The `branch.base` a text of the team's file names; None when it names none or does
    not read, which the load refuses itself."""
    text = (body or b"").decode("utf-8", errors="replace")
    try:
        branch = tomllib.loads(text).get("branch", {})
    except tomllib.TOMLDecodeError:
        return None
    base = branch.get("base") if isinstance(branch, dict) else None
    return base if isinstance(base, str) and base.strip() else None


def bases(checkout: Path, working: bytes | None) -> tuple[str, ...]:
    """The branches that may be the base: origin's default, then the one the working tree's
    file names, each once."""
    git = checkout / ".git"
    found = (symbolic(git / "refs/remotes/origin/HEAD", ORIGIN), named_base(working))
    return tuple(dict.fromkeys(branch for branch in found if branch))


def team_text(checkout: Path, git: GitFacts | None = None) -> tuple[bytes | None, str]:
    """The text of the team's file that counts for `checkout`, None when there is none, and
    its name: `.lem/settings.toml`, or `BASE@COMMIT:.lem/settings.toml` for the base's."""
    path = checkout / places.TEAM
    working = path.read_bytes() if path.is_file() else None
    candidates = bases(checkout, working)
    if not candidates:
        return working, OWN
    found = committed(checkout, candidates, git or GitCli(environ=os.environ))
    head = symbolic(checkout / ".git" / "HEAD", REF)
    if found is None or head == branch_of(found[1]):
        return working, OWN
    return found


def committed(
    checkout: Path, candidates: tuple[str, ...], git: GitFacts
) -> tuple[bytes, str] | None:
    """The team's file as the base has it: the first of `candidates` whose newest commit holds
    the file, followed to the base that file names; None when no candidate holds it (an
    onboarding)."""
    for start in candidates:
        body = shown(checkout, start, git)
        if body is not None:
            return followed(checkout, (start, body), git)
    return None


def followed(
    checkout: Path, found: tuple[str, bytes], git: GitFacts
) -> tuple[bytes, str]:
    """The file of the base that the file `found` (its branch, its bytes) names; refused when
    that base holds none, since the base's own file is the one Lem reads."""
    start, body = found
    named = named_base(body) or start
    if named != start:
        body = shown(checkout, named, git)
    if body is None:
        raise Refusal(
            "settings-base",
            f"{start}:{OWN} names {named!r} as branch.base, and {named} holds no {OWN}",
            f"commit {OWN} on {named}, or name the base that holds it in {start}'s file",
        )
    tip = git.tip(checkout, f"{HEADS}{named}") or ""
    short = tip[:SHORT]
    return body, f"{named}@{short}:{OWN}"


def shown(checkout: Path, branch: str, git: GitFacts) -> bytes | None:
    """The team's file as the local `branch` has it committed; None when the branch or its file
    is not there; refused when git cannot read it, since no other text stands in for it."""
    try:
        return git.show(checkout, f"{HEADS}{branch}", OWN)
    except Unanswered as failed:
        raise unread(branch, failed.said) from failed


def unread(copy: str, said: str) -> Refusal:
    """The refusal of a read of the team's file as the branch `copy` (`main`, or `origin/main`
    for origin's copy) has it committed that git could not answer: git's words `said` in its
    why, and the repair in its fix."""
    return Refusal(
        "settings-base",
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
        return f"run {line}, as git says, then the command again"
    fix = f"run {REFETCH}, which fetches every object from origin again, then the command again"
    if copy.startswith(ORIGIN_COPY):
        return fix
    return (
        f"{fix}; origin cannot give back what only commits of {copy} that were never "
        f"pushed hold, and {FSCK} lists what is lost"
    )


def branch_of(said: str) -> str | None:
    """The base a name of the team's file, or a refusal that opens with it, says the file was
    read from; None for the working tree's."""
    found = READ_FROM.match(said)
    return found[1] if found else None
