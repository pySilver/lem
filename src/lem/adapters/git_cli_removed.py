"""The lines a range removes through real git (`GitRemoved`): one `git diff -U0` of the range with
no rename folded, read file by file, each line the older commit loses kept as written, a deleted
file whole, with no pattern of paths and no language; a file whose diff git gives as binary by
its path with no lines, which the reviewer reads in the diff
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, rule D and decision 1).

A file's part of the diff opens with its `diff --git a/PATH b/PATH` line, the one place a patch
names its path; with no rename both sides name the same path, which git quotes in C's way where
it holds an unusual byte. A path git splits into two parts (a file that became a link) is one
entry."""

import os
import re
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.adapters.git_cli_changes import BARE_DIFF
from lem.adapters.git_cli_shell import Shell
from lem.ports.faults import Unanswered
from lem.ports.git_changes import Removed

if TYPE_CHECKING:
    from pathlib import Path

# The range's diff with no context and no rename folded, with git's own prefixes and paths from
# the top whatever the configuration says, so that each file's line reads the same way.
REMOVALS = (*BARE_DIFF, "--src-prefix=a/", "--dst-prefix=b/", "--no-relative")
# The line that opens a file's part, a hunk's header, and the lines of a part's head that say
# its file is binary or new.
OPENING = b"diff --git "
HUNK = b"@@"
BINARY = b"Binary files "
ADDED = b"new file mode"
# The mark of a line the older commit loses, in a hunk.
LOST = b"-"
OLDER = b"a/"
NEWER = b"b/"
# What a file's line holds beside its path, twice: the two prefixes and the space between them.
SIDES = b"a/ b/"
# A path git quoted: double quotes around it, each unusual byte a backslash and a letter, or
# three octal digits.
QUOTED = re.compile(rb'^"((?:[^"\\]|\\.)*)"', re.DOTALL)
ESCAPE = re.compile(rb"\\(?:([0-7]{3})|(.))", re.DOTALL)
LETTERS = MappingProxyType(
    {
        b"a": b"\a",
        b"b": b"\b",
        b"t": b"\t",
        b"n": b"\n",
        b"v": b"\v",
        b"f": b"\f",
        b"r": b"\r",
    }
)

type Part = list[bytes]


class Removals(Shell):
    """Each line a range removes, by file."""

    def removed(self, where: Path, since: str, until: str) -> tuple[Removed, ...]:
        return removed_in(self.output(where, *REMOVALS, since, until))


def removed_in(found: bytes) -> tuple[Removed, ...]:
    """The entries of a `REMOVALS` diff, each path once, in the diff's order."""
    files: dict[str, list[str]] = {}
    for part in parts_of(found):
        lost = lost_in(part)
        if lost is not None:
            files.setdefault(path_of(part[0]), []).extend(lost)
    return tuple(
        Removed(path=path, lines=tuple(lines)) for path, lines in files.items()
    )


def parts_of(found: bytes) -> list[Part]:
    """The lines of each file's part of a diff, each opening with its `diff --git` line."""
    parts: list[Part] = []
    for line in found.split(b"\n"):
        if line.startswith(OPENING):
            parts.append([line])
        elif parts:
            parts[-1].append(line)
    return parts


def lost_in(part: Part) -> tuple[str, ...] | None:
    """The lines one file's part removes; none for a binary file the older commit holds, whose
    lines git does not give; None for a part that removes nothing."""
    first = head_size(part)
    lost = lines_lost(part[first:])
    if lost:
        return lost
    return () if binary_kept(part[1:first]) else None


def head_size(part: Part) -> int:
    """How many lines of a file's part come before its first hunk."""
    for index, line in enumerate(part):
        if line.startswith(HUNK):
            return index
    return len(part)


def lines_lost(hunks: Part) -> tuple[str, ...]:
    """The lines the hunks of a file's part remove, each as written, without its mark."""
    marked = (line for line in hunks if line.startswith(LOST))
    return tuple(line.removeprefix(LOST).decode(errors="replace") for line in marked)


def binary_kept(head: Part) -> bool:
    """Whether a part's head says that its file is binary and that the older commit holds it."""
    binary = any(line.startswith(BINARY) for line in head)
    return binary and not any(line.startswith(ADDED) for line in head)


def path_of(line: bytes) -> str:
    """The one path a file's `diff --git a/PATH b/PATH` line names, as a filesystem path."""
    named = line.removeprefix(OPENING)
    quoted = QUOTED.match(named)
    if quoted:
        path = unquoted(quoted.group(1))
        return os.fsdecode(path.removeprefix(OLDER))
    return os.fsdecode(plain_path(line, named))


def plain_path(line: bytes, named: bytes) -> bytes:
    """The path of a file's line that git did not quote: the same path on both sides."""
    size = (len(named) - len(SIDES)) // 2
    path = named.removeprefix(OLDER)[:size]
    whole = b" ".join((OLDER + path, NEWER + path))
    if named != whole:
        raise Unanswered("git", f"a diff's file line names no one path: {line!r}")
    return path


def unquoted(text: bytes) -> bytes:
    """A path git quoted in C's way, with its quotes taken off, as its bytes."""
    return ESCAPE.sub(byte_of, text)


def byte_of(escape: re.Match[bytes]) -> bytes:
    """The byte one backslash escape of a quoted path stands for."""
    octal, letter = escape.groups()
    if octal:
        return bytes((int(octal, 8),))
    return LETTERS.get(letter, letter)
