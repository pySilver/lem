"""The facts of the refs of the `Git` port through real git (`GitRefs`): origin's default
branch, the commit a full ref names, the branches whose tip holds a path, whether a
checkout's file is a given text as git would commit it, and the tips of every branch, local or
origin's copy, with origin's default branch, in one `for-each-ref`.

A ref or a path is absent only by git's own answer that it is not there: `symbolic-ref --quiet`
and `rev-parse --verify --quiet` exit 1, and `ls-tree` exits 0 with no line. Every other failure
raises `Unanswered` with git's words, so that a ref or a file git cannot read never passes for
one that is not there.
"""

import hashlib
import subprocess
from typing import TYPE_CHECKING

from lem.adapters.git_cli_facts import said_by
from lem.adapters.git_cli_shell import GIT, QUIET, TIMEOUT, Shell, last_words, own
from lem.ports.faults import Unanswered
from lem.ports.git_refs import Tips

if TYPE_CHECKING:
    from pathlib import Path

ORIGIN_HEAD = "refs/remotes/origin/HEAD"
FETCHED = "refs/remotes/origin/"
HEADS = "refs/heads/"
# One line of `for-each-ref` for each tip: its commit, its full name and, for a symbolic ref
# (origin's HEAD), the ref it names.
TIPS = "--format=%(objectname) %(refname) %(symref)"
# How `cat-file --batch-check` answers a name that gives no object, and the kind of a file.
MISSING = " missing"
BLOB = "blob"
# The length of an object id of each of git's two object formats, and its digest.
DIGESTS = ((40, "sha1"), (64, "sha256"))


class Refs(Shell):
    """Origin's default branch, a ref's commit, the branches that hold a path, whether a
    checkout's file is a text as git would commit it, and every branch's tip."""

    def origin_default(self, where: Path) -> str | None:
        ran = self.tried(where, "symbolic-ref", QUIET, ORIGIN_HEAD)
        if ran.returncode == 1:
            return None
        if ran.returncode:
            raise Unanswered(GIT, last_words(ran))
        named = ran.stdout.strip()
        return named.removeprefix(FETCHED) if named.startswith(FETCHED) else None

    def ref_of(self, where: Path, ref: str) -> str | None:
        ran = self.tried(where, "rev-parse", "--verify", QUIET, ref)
        if ran.returncode == 1:
            return None
        if ran.returncode:
            raise Unanswered(GIT, last_words(ran))
        return ran.stdout.strip()

    def holding(self, where: Path, path: str) -> tuple[str, ...]:
        return holders(self, where, tips(self, where), path)

    def unchanged(self, where: Path, path: str, body: bytes) -> bool:
        found = self.said(where, "hash-object", f"--path={path}", "--", path)
        return found == blob_id(body, found)

    def branch_tips(self, where: Path) -> Tips:
        lines = self.said(where, "for-each-ref", TIPS, HEADS, FETCHED).splitlines()
        rows = [f"{line} ".split(" ", 2) for line in lines]
        return Tips(
            local=local_of(rows), fetched=fetched_of(rows), default=default_of(rows)
        )


def local_of(rows: list[list[str]]) -> dict[str, str]:
    """Each local branch's tip by its name, of the `for-each-ref` rows of `TIPS`."""
    return {
        ref.removeprefix(HEADS): sha for sha, ref, _ in rows if ref.startswith(HEADS)
    }


def fetched_of(rows: list[list[str]]) -> dict[str, str]:
    """The tip of origin's copy of each branch by the branch's name, of the rows; origin's
    HEAD, a name of another of them, is left out."""
    return {
        ref.removeprefix(FETCHED): sha
        for sha, ref, symref in rows
        if ref.startswith(FETCHED) and not symref.strip()
    }


def default_of(rows: list[list[str]]) -> str | None:
    """The branch origin's HEAD names, of the rows; None when the clone records none."""
    named = (symref.strip() for _, ref, symref in rows if ref == ORIGIN_HEAD)
    symref = next(named, "")
    return symref.removeprefix(FETCHED) if symref.startswith(FETCHED) else None


def tips(shell: Shell, where: Path) -> dict[str, str]:
    """The tip of each local branch (`main`) and of each of origin's copies (`origin/main`), by
    its short name; origin's HEAD, a name of another of them, is left out."""
    found: dict[str, str] = {}
    for line in shell.said(where, "for-each-ref", TIPS, HEADS, FETCHED).splitlines():
        sha, ref, symref = f"{line} ".split(" ", 2)
        if not symref.strip():
            found[short(ref)] = sha
    return found


def holders(
    shell: Shell, where: Path, found: dict[str, str], path: str
) -> tuple[str, ...]:
    """The branches of `found` (each tip by its name) that hold the file `path`, by one batch
    of `cat-file`."""
    if not found:
        return ()
    shas = tuple(dict.fromkeys(found.values()))
    answers = checked(shell, where, shas, path)
    held: list[str] = []
    for name, sha in found.items():
        if holds(shell, where, f"{sha}:{path}", answers[sha]):
            held.append(name)
    return tuple(held)


def checked(
    shell: Shell, where: Path, shas: tuple[str, ...], path: str
) -> dict[str, str]:
    """`git cat-file --batch-check`'s line for `path` at each commit of `shas`, by commit."""
    names = [f"{sha}:{path}" for sha in shas]
    try:
        ran = subprocess.run(
            [GIT, "-C", str(where), "cat-file", "--batch-check"],
            input="".join(f"{name}\n" for name in names),
            capture_output=True,
            text=True,
            env=own(shell.environ),
            timeout=TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Unanswered(GIT, str(error)) from error
    if ran.returncode:
        raise Unanswered(GIT, last_words(ran))
    answers = ran.stdout.splitlines()
    if len(answers) != len(names):
        raise Unanswered(GIT, f"cat-file answered {len(answers)} of {len(names)} names")
    return dict(zip(shas, answers, strict=True))


def holds(shell: Shell, where: Path, named: str, answer: str) -> bool:
    """Whether `named` (`COMMIT:PATH`) is a file, by the batch's `answer`; an answer of
    "missing" is no such path only when `ls-tree` lists none, and else an object git cannot
    read."""
    if not answer.endswith(MISSING):
        return answer.split(" ")[1:2] == [BLOB]
    commit, _, path = named.partition(":")
    listed = shell.raw(where, "ls-tree", "--full-tree", commit, "--", path)
    if listed.returncode:
        raise Unanswered(GIT, said_by(listed))
    if listed.stdout:
        raise Unanswered(GIT, f"the object of {named} is missing")
    return False


def short(ref: str) -> str:
    """A branch's name as a person writes it: `main`, or `origin/main` for origin's copy."""
    if ref.startswith(FETCHED):
        return f"origin/{ref.removeprefix(FETCHED)}"
    return ref.removeprefix(HEADS)


def blob_id(body: bytes, like: str) -> str:
    """The id git gives the file `body`, in the object format of the id `like`."""
    named = dict(DIGESTS).get(len(like))
    if named is None:
        raise Unanswered(
            GIT, f"hash-object gave {like!r}, an id of no object format git has"
        )
    digest = hashlib.new(named, usedforsecurity=False)
    digest.update(b"blob %d\0" % len(body))
    digest.update(body)
    return digest.hexdigest()
