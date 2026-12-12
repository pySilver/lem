"""Which text of the team's file counts: the base branch's committed file, read from the newer
of the local branch and origin's copy of it, but on the base itself an edit the developer has
not committed.

Another branch checked out in the main checkout is no rule for the tasks that run (audit M-F5,
2026-11-17: `gh pr checkout 57` in the main checkout changed `branch.land` and the topics for
every task), and no branch chooses its own base: the base is origin's default branch, as the
clone records it, or the base that branch's committed file names, which must name itself
(`followed`). Its file is that of the newer copy (`base_copy.py`), so that a clone of one branch
and a local base older than a merge on GitHub read the merge, while a commit of the local base
that origin does not have still counts.

The checked-out file counts while Lem is not set up: no copy of the default holds the file, and
no branch other than the checked-out one, nor origin's copy of it, does (an onboarding, which
`lem init` commits on its own branch first). It counts too in a folder with no `.git`, which
no repository holds, so that no branch is there to choose anything. Where another branch holds
it, a clone with no record of origin's default is refused, with the command that records it, as
is a default whose copies hold none. On the base itself, the working file counts when git,
with its checkout conversion undone, says it is not the local base's committed file: the
developer's own edit, which counts at once; a clean checkout of a base older than origin's
reads origin's copy.

Every read goes through the `Git` port, never the files under `.git`, so that a repository
whose refs git keeps in a reftable answers too. A read that git cannot answer (a lost object, a
repository git refuses as another owner's) is refused as `settings-base`, with git's words and
the command that repairs it (`base_refusals.py`), and never gives the working tree's file in
its place.
"""

import os
import re
import tomllib
from contextvars import ContextVar
from typing import TYPE_CHECKING

from lem.adapters.git_cli import GitCli
from lem.ports.faults import Unanswered
from lem.settings import places
from lem.settings.base_copy import newest, shown, tip_of
from lem.settings.base_refusals import (
    ORIGIN_COPY,
    OWN,
    no_default,
    none_named,
    not_itself,
    off_default,
    unread,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git import GitFacts
    from lem.settings.base_copy import Copy

# A branch's name, or None for none: the checkout's branch and origin's default.
type Maybe = str | None
ORIGIN = "ref: refs/remotes/origin/"
# The words of a refusal for origin's default branch when git cannot name it.
UNNAMED = "origin's default branch"
# The name of the base's committed file: BASE@COMMIT:.lem/settings.toml, with `origin/` before
# the base for origin's copy.
READ_FROM = re.compile(rf"(\S+)@[0-9a-f]*:{re.escape(OWN)}")
# One answer of git to whether the working team's file of a checkout is a committed text: the
# checkout, the text and the answer (`edited`).
type Heard = tuple[Path, bytes, bool]
# The answers `edited` gave in this thread while a keeper of the loaded settings listens
# (`views_kept.py`): each rests on git's conversion of the file, its attributes and its config,
# which no stamp or ref shows, so the keeper asks it again before it keeps a load.
HEARD: ContextVar[list[Heard] | None] = ContextVar("heard", default=None)


def symbolic(path: Path, prefix: str) -> str | None:
    """The branch a symbolic ref file names after `prefix`; None when it names none."""
    try:
        said = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return said.removeprefix(prefix) if said.startswith(prefix) else None


def hinted(checkout: Path) -> str:
    """The branch the words of a refusal name when git cannot say origin's default (a
    repository git refuses as another owner's) or records none: the one the file
    `.git/refs/remotes/origin/HEAD` names, else "origin's default branch". Words only: no read
    takes its base from it."""
    named = symbolic(checkout / ".git" / "refs/remotes/origin/HEAD", ORIGIN)
    return named or UNNAMED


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


def team_text(checkout: Path, git: GitFacts | None = None) -> tuple[bytes | None, str]:
    """The text of the team's file that counts for `checkout`, None when there is none, and
    its name: `.lem/settings.toml`, or `BASE@COMMIT:.lem/settings.toml` for the base's, with
    `origin/` before the base for origin's copy."""
    if not (checkout / ".git").exists():
        return working_of(checkout), OWN
    reader = git or GitCli(environ=os.environ)
    default = default_of(checkout, reader)
    head = checked_out(checkout, reader, default or hinted(checkout))
    found = None if default is None else newest(checkout, default, reader)
    if default is None or found is None:
        unset(checkout, (head, default), reader)
        return working_of(checkout), OWN
    return counted(checkout, head, followed(checkout, found, reader), reader)


def working_of(checkout: Path) -> bytes | None:
    """The team's file of the working tree of `checkout`; None when it is not there."""
    path = checkout / places.TEAM
    return path.read_bytes() if path.is_file() else None


def counted(
    checkout: Path, head: str | None, chosen: Copy, git: GitFacts
) -> tuple[bytes | None, str]:
    """The text that counts of the base's file `chosen`, with the checkout on the branch
    `head`: the working file for the developer's edit on the base itself, else the copy."""
    working = working_of(checkout)
    if head == chosen.branch and edited(checkout, working, chosen, git):
        return working, OWN
    return chosen.body, chosen.name


def default_of(checkout: Path, git: GitFacts) -> str | None:
    """Origin's default branch, as the clone records it; None when it records none."""
    try:
        return git.origin_default(checkout)
    except Unanswered as failed:
        raise unread(hinted(checkout), failed.said) from failed


def checked_out(checkout: Path, git: GitFacts, copy: str) -> str | None:
    """The branch `checkout` is on, None when it is on none; a failure names `copy`, the
    base the read was for."""
    try:
        return git.branch_of(checkout)
    except Unanswered as failed:
        raise unread(copy, failed.said) from failed


def unset(checkout: Path, named: tuple[Maybe, Maybe], git: GitFacts) -> None:
    """Refuse a checkout where Lem is set up and its base cannot be told: with the checkout's
    branch and origin's default `named`, a branch other than the checked-out one, local or
    origin's copy, holds a committed team's file."""
    head, default = named
    try:
        holding = git.holding(checkout, OWN)
    except Unanswered as failed:
        raise unread(default or "a branch", failed.said) from failed
    own = (head, f"{ORIGIN_COPY}{head}")
    others = tuple(branch for branch in holding if not head or branch not in own)
    if not others:
        return
    if default is None:
        raise no_default(others)
    raise off_default(default, others)


def followed(checkout: Path, found: Copy, git: GitFacts) -> Copy:
    """The file of the base that the default's file `found` names, itself when it names none
    or itself; refused when that base holds no file, or its own file names another base."""
    named = named_base(found.body) or found.branch
    if named == found.branch:
        return found
    other = newest(checkout, named, git)
    if other is None:
        raise none_named(found.branch, named)
    again = named_base(other.body) or named
    if again != named:
        raise not_itself(found.branch, named, again)
    return other


def edited(checkout: Path, working: bytes | None, chosen: Copy, git: GitFacts) -> bool:
    """Whether the working file of a checkout on the base is the developer's edit: always
    when the local base is the newer copy, which the working file then stands for; else when
    git says it is not the local base's committed file, or when he deleted the file that the
    local base's commit holds, which leaves no team's file."""
    if chosen.local:
        return True
    local = tip_of(checkout, chosen.branch, git)
    committed = None if local is None else shown(checkout, local, chosen.branch, git)
    if working is None or committed is None:
        return working is not committed
    try:
        same = git.unchanged(checkout, OWN, committed)
    except Unanswered as failed:
        raise unread(chosen.branch, failed.said) from failed
    heard = HEARD.get()
    if heard is not None:
        heard.append((checkout, committed, same))
    return not same


def on_base(checkout: Path, git: GitFacts | None, copy: str) -> bool:
    """Whether the main checkout is on the branch whose copy `copy` the reader read: never
    for the local copy, for which the reader gives the working file there, else by git."""
    branch = copy.removeprefix(ORIGIN_COPY)
    if copy == branch:
        return False
    return checked_out(checkout, git or GitCli(environ=os.environ), copy) == branch


def held(checkout: Path, name: str) -> bool:
    """Whether the text of the team's file named `name`, as `team_text` gave it, is there: the
    base's committed file always, the working tree's while it is on disk. With none, Lem is not
    set up in `checkout`."""
    return name != OWN or (checkout / places.TEAM).is_file()


def branch_of(said: str) -> str | None:
    """The base a name of the team's file, or a refusal that opens with it, says the file was
    read from, with `origin/` dropped for origin's copy; None for the working tree's."""
    found = READ_FROM.match(said)
    return found[1].removeprefix(ORIGIN_COPY) if found else None


def copy_of(said: str) -> str | None:
    """The copy a name of the team's file says was read: `main`, or `origin/main` for origin's
    copy; None for the working tree's."""
    found = READ_FROM.match(said)
    return found[1] if found else None
