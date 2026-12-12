"""The move of Lem's own build of `main` after a merge of Lem (the plan
fresh-lem-after-each-merge, task 3).

`lem land merged` runs it after its step ended and the task landed, outside the task's step
lock, so a move never holds the landing. It moves only on a Mac whose switch says `main`, for a
task whose merge went into `main`, in a repository whose `origin` names the same repository as
Lem's own clone does (host, owner and name, so that an SSH and an HTTPS address match): a part
of a feature that lands into its feature's branch, or a merge of another project, moves nothing.
A move that fails never stops the landing: the task has landed, and the move's end in
`main/moved` (`ended.py`) says why, which the board shows; a merge step that a refused edit of
the pull request's text stops has not ended, and the move comes with its next try. Of the main
checkout, only the `origin` address of its configuration is read, to tell Lem's own repository;
the move reads neither its branch nor its files (`move.py`).
"""

import contextlib
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from lem.app.init import origin
from lem.app.main_build import ended, move
from lem.hooks import switch
from lem.kernel.errors import Fault, Refusal
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.landing.merge import Merged
    from lem.store.places import Workspace

# The branch of Lem's repository its build follows (`move.FETCH`).
BRANCH = "main"
LANDED = "landed"
SCHEME = "://"
SUFFIX = ".git"
# What a move, or a look at an `origin` address (`init.origin`, its time limit), raises when it
# fails; an exception of another kind, a defect of Lem's code, still ends the command.
FAILURES = (Refusal, Fault, OSError, subprocess.SubprocessError)
# A repository's address names its owner and its name, in this order, after the host.
PARTS = 2

type Named = tuple[str, str, str]


def moves(
    *, runs: str, destination: str, repository: str | None, clone: str | None
) -> bool:
    """Whether a merge moves Lem's own build of `main`: the switch says `main` (`runs`), the
    merge went into `main` (`destination`, as `Merged` holds it), and the `origin` address of
    the task's repository (`repository`) names the same repository as the `origin` address of
    Lem's own clone (`clone`); an address that is not there moves nothing."""
    if runs != switch.MAIN or destination != BRANCH:
        return False
    return repository is not None and clone is not None and same(repository, clone)


def same(one: str, other: str) -> bool:
    """Whether two addresses of a repository name the same one: the same text, or the same
    host, owner and name, whatever their case, their scheme and a `.git` at the end."""
    if one.strip() == other.strip():
        return True
    named = named_of(one)
    return named is not None and named == named_of(other)


def named_of(address: str) -> Named | None:
    """The host, the owner and the name an address names, in lower case: `https://HOST/O/N`,
    `ssh://git@HOST/O/N` and `git@HOST:O/N`, each with or without `.git`; None for a path or
    any other address."""
    host, where = split_of(address.strip())
    words = where.strip("/").removesuffix(SUFFIX).casefold().split("/")
    if not host or len(words) != PARTS or not all(words):
        return None
    owner, name = words
    return host.casefold(), owner, name


def split_of(text: str) -> tuple[str, str]:
    """The host and the path of the address `text`, by its scheme, or as git's `HOST:PATH`
    with a user before the host; no host for a path."""
    if SCHEME in text:
        split = urlsplit(text)
        return split.hostname or "", split.path
    before, colon, where = text.partition(":")
    if not colon:
        return "", text
    return before.rpartition("@")[2], where


def followed(
    workspace: Workspace, slug: str, environ: Mapping[str, str]
) -> ended.Ended | None:
    """Move Lem's own build of `main` after the task `slug` of `workspace` landed, when its
    merge moves it; the last end in Lem's home folder after it, or None when this merge moves
    nothing. A move that fails, or a look at an `origin` address that git does not answer, is
    never raised: the task has landed."""
    merged = landed_merge(workspace, slug)
    home = switch.home(environ)
    if merged is None or home is None:
        return None
    with contextlib.suppress(*FAILURES):
        if not due(workspace, merged, home, environ):
            return None
        move.moved(Path(home), environ)
    return ended.read(home)


def due(
    workspace: Workspace, merged: Merged, home: str, environ: Mapping[str, str]
) -> bool:
    """Whether the merge `merged` of a task of `workspace` moves the build of Lem's home
    folder `home`, by the rule of `moves`."""
    return moves(
        runs=switch.runs(home),
        destination=merged.destination,
        repository=origin.origin_url(workspace.checkout, environ),
        clone=clone_url(home, environ),
    )


def clone_url(home: str, environ: Mapping[str, str]) -> str | None:
    """The `origin` address of Lem's own clone in the home folder `home`; None with no clone."""
    clone = Path(switch.main_folder(home)) / switch.CLONE
    return origin.origin_url(clone, environ) if clone.is_dir() else None


def landed_merge(workspace: Workspace, slug: str) -> Merged | None:
    """The merge of the task `slug` when the task has landed; None for any other end."""
    record = tasks.read(workspace.state, slug)
    landing = record.landing
    if record.task.status != LANDED or landing is None:
        return None
    return landing.merged
