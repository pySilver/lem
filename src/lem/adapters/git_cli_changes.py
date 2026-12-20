"""The facts of paths of the `Git` port through real git (`GitChanges`): the paths a range
changed, those it deleted or moved, the lines of its hunks in one path and its whole diff, the
commits a base holds already by their patch and the commits of a tip after an earlier one
(`GitPatches`), a merge commit's diff against git's own merge of its parents, the message of
each commit of a range, and the tip of every local branch.
Paths keep the names git wrote (`-z`), so they can name a file again."""

import os
import re
from itertools import batched
from operator import attrgetter
from typing import TYPE_CHECKING

from lem.adapters.git_cli_facts import LOG_FIELDS, commit_of
from lem.adapters.git_cli_shell import Shell
from lem.ports.git_changes import Gone, Message
from lem.ports.git_facts import Lines

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from lem.ports.git_facts import Commit

# A hunk's header in a diff: the older side's first line and count (1 when git leaves it out),
# the newer side's, and the line git names after the second `@@`, if any.
HUNK = re.compile(rb"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@(?: (.*))?$")
# A diff of the files' own text: no color, no external diff and no text conversion, which would
# show and number another text than the file's.
PLAIN_TEXT = ("--no-color", "--no-ext-diff", "--no-textconv")
PATCH = ("diff", *PLAIN_TEXT)
NUL = "-z"
DECODE_ERRORS = "replace"
# A diff whose lines are the file's own, with no context and no rename folded.
BARE_DIFF = (*PATCH, "-U0", "--no-renames")

# The rows of a range's deleted and moved paths, a move paired by git's rename detection.
GONE = ("diff", "--name-status", "-M", "--diff-filter=DR", NUL)
# The status of a moved path in such a row (`R100`, `R087`): two paths follow it, not one.
MOVED = b"R"

# `git log --cherry-mark`'s mark of a commit whose patch the other side holds, before the fields
# of `git_cli_facts.LOG_FIELDS`.
SAME = "="
MARKED = f"--format=%m%x00{LOG_FIELDS}"
PLAIN = f"--format={LOG_FIELDS}"
# One local branch on each line of `git for-each-ref`: its commit, then its name after
# `refs/heads/`. A branch's name holds no space and no line end (git-check-ref-format).
HEADS = ("for-each-ref", "--format=%(objectname) %(refname:lstrip=2)", "refs/heads")
# Each commit of a range, oldest first, as a NUL, its sha, a NUL and its whole message: git
# keeps no NUL in a message, so the NULs part the commits.
BODIES = ("log", "--reverse", "--format=%x00%H%x00%B")

# A combined diff has one column per parent. It leaves out a path inherited
# unchanged from any parent. A root commit adds its whole tree.
OUTGOING = ("diff-tree", "-r", "-c", "--root", "--no-commit-id", "--no-renames")
ADDITIONS = (*OUTGOING, "-p", "-U0", "--text", *PLAIN_TEXT)

DOCS = ("ls-tree", "-r", NUL)
END = "--"


class Patches(Shell):
    """The commits a rebase leaves out because the base holds their patch, and the commits of a
    tip after an earlier one, each a `git log` of the two sides by their patch; and the message
    of each commit of a range."""

    def doc_modes(self, where: Path, rev: str) -> dict[str, str]:
        """Every docs path in the tree with its Git mode, even on a case-insensitive disk."""
        rows = self.output(where, *DOCS, rev, END, "docs")
        modes: dict[str, str] = {}
        for row in rows.split(b"\0"):
            if row:
                fields, name = row.split(b"\t", 1)
                modes[os.fsdecode(name)] = fields.split()[0].decode()
        return modes

    def additions(self, where: Path, commit: Commit) -> str:
        """Return each line new to every parent. Only LF ends a line in a git patch."""
        named = (*OUTGOING, "--name-only", "--diff-filter=d", NUL)
        paths = listed_paths(self, where, *named, commit.sha)
        rows = self.output(where, *ADDITIONS, commit.sha, END).split(b"\n")
        prefix = b"+" * max(1, len(commit.parents))
        added = b"\n".join(row for row in rows if row.startswith(prefix))
        return "\n".join((*paths, added.decode(errors=DECODE_ERRORS)))

    def bodies(self, where: Path, since: str, until: str) -> tuple[Message, ...]:
        span = f"{since}..{until}"
        return messages_of(self.said(where, *BODIES, span, END))

    def left_out(self, where: Path, onto: str, tip: str) -> tuple[Commit, ...]:
        marks = ("log", "--cherry-mark", "--right-only", "--no-merges", "--reverse")
        span = f"{onto}...{tip}"
        return same_patch(self.output(where, *marks, MARKED, span).decode())

    def commits_after(
        self, where: Path, earlier: str, tip: str, base: str
    ) -> tuple[Commit, ...]:
        picked = ("log", "--cherry-pick", "--right-only", "--no-merges", "--reverse")
        span = (f"{earlier}...{tip}", f"^{base}")
        found = self.output(where, *picked, PLAIN, *span, END).decode()
        return tuple(commit_of(line) for line in found.split("\n") if line)


class Changes(Patches):
    """The paths of a range and the lines of one path's hunks, a merge's own changes, a merge in
    progress and the tip of every local branch; and the commits of a tip by their patch
    (`Patches`)."""

    def changed_paths(self, where: Path, since: str, until: str) -> tuple[str, ...]:
        named = ("diff", "--name-only", "--no-renames", NUL, since, until)
        return listed_paths(self, where, *named)

    def gone(self, where: Path, since: str, until: str) -> tuple[Gone, ...]:
        listed = self.output(where, *GONE, since, until)
        fields = iter(listed.split(b"\0"))
        found = [row_of(status, fields) for status in fields if status]
        return tuple(sorted(found, key=attrgetter("path")))

    def changed_lines(
        self, where: Path, since: str, until: str, path: str
    ) -> tuple[Lines, ...]:
        named = (*BARE_DIFF, since, until, END, f":(literal){path}")
        found = self.output(where, *named).split(b"\n")
        return tuple(hunk_of(match) for match in map(HUNK.match, found) if match)

    def patch(self, where: Path, since: str, until: str) -> str:
        return self.output(where, *PATCH, since, until).decode(errors=DECODE_ERRORS)

    def remerge(self, where: Path, commit: str) -> str:
        shown = ("show", "--remerge-diff", "--format=", "--no-color", "--no-ext-diff")
        return self.output(where, *shown, commit).decode(errors=DECODE_ERRORS)

    def merge_head(self, where: Path) -> str | None:
        return self.commit_at(where, "MERGE_HEAD")

    def heads(self, where: Path) -> dict[str, str]:
        lines = self.said(where, *HEADS).splitlines()
        rows = (line.partition(" ") for line in lines)
        return {name: sha for sha, _, name in rows if name}


def listed_paths(shell: Shell, where: Path, *args: str) -> tuple[str, ...]:
    """The names of a `-z` list git gives for `args`, as filesystem paths."""
    paths = shell.output(where, *args).split(b"\0")
    return tuple(os.fsdecode(path) for path in paths if path)


def messages_of(found: str) -> tuple[Message, ...]:
    """The commits of a `BODIES` log, each its sha and its message with no line end after
    it."""
    fields = found.split("\0")[1:]
    pairs = batched(fields, 2, strict=True)
    return tuple(message_of(*pair) for pair in pairs)


def message_of(sha: str, body: str) -> Message:
    """One commit of a `BODIES` log."""
    return Message(sha=sha, body=body.rstrip("\n"))


def row_of(status: bytes, fields: Iterator[bytes]) -> Gone:
    """One row of a `GONE` list after its STATUS: its path, and for a move the path it went
    to, each the next of FIELDS."""
    path = os.fsdecode(next(fields, b""))
    if not status.startswith(MOVED):
        return Gone(path=path)
    return Gone(path=path, to=os.fsdecode(next(fields, b"")))


def same_patch(found: str) -> tuple[Commit, ...]:
    """The commits of a `MARKED` log whose patch the other side holds, in its order."""
    lines = (line.split("\0", 1) for line in found.split("\n") if line)
    same = (rest for mark, rest in lines if mark == SAME)
    return tuple(map(commit_of, same))


def hunk_of(header: re.Match[bytes]) -> Lines:
    """The lines of the older side that a hunk's header names, with the line git names after
    it: `-12,3` is lines 12 to 14, `-12` line 12 alone, and `-12,0` adds lines after line 12."""
    start, count, function = header.groups()
    first = int(start)
    last = first + max(int(count or b"1") - 1, 0)
    return Lines(first=first, last=last, function=named_of(function))


def named_of(function: bytes | None) -> str | None:
    """The line git names in a hunk's header, or None when it names none."""
    return function.decode(errors="replace") if function else None
