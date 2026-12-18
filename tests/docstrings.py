"""The docstring gate: a branch fails when it adds a docstring over its cap or makes one longer.

The cap is 15 lines for a module's docstring and 5 for a class's or a function's, counted on
`inspect.cleandoc` of its text, the blank lines inside it too. The gate reads each Python file
the branch changes (`levels.diff_of`), at the fork in one `git cat-file --batch` process and at
the tip from the worktree. A docstring over its cap passes when it claims a docstring of the
fork's changed files, each of which lets one through, in three passes from the closest match to
the loosest: the same file, name and text; the same text and cap; the same file and name, as
long or longer. So a moved file and a renamed function pass, and of a function and its copy one
fails; a docstring already too long when the gate came stays until someone cuts it.

`findings` is a pure function of the fork's texts and the tip's, for a unit case; `checkout`
runs it on the branch of a checkout, for the case of `tests/gates.py`.
"""

import ast
import os
import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.adapters.git_cli_shell import own
from levels import Unread, diff_of, git_line

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping, Sequence
    from pathlib import Path

MODULE_CAP = 15
OTHER_CAP = 5
# The name a finding gives the docstring of a module, which no class or function can take.
MODULE = "<module>"
FIX = (
    "cut each docstring to its cap: say what the code does and why, and leave the plan, its "
    "decisions and their dates to git and docs/plans/"
)
type Definition = ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef


@dataclass(frozen=True)
class Docstring:
    """One docstring of a file: the file's path, the qualified name of what holds it, its
    cleaned text, its count of lines and the cap of its kind."""

    path: str
    name: str
    text: str
    lines: int
    cap: int


def docstrings(path: str, source: str) -> list[Docstring]:
    """Each docstring of the module SOURCE at PATH, of the module, a class or a function at any
    depth, in the order of its lines; SyntaxError when SOURCE does not parse."""
    tree = ast.parse(source, filename=path)
    found = [_held(path, MODULE, tree, MODULE_CAP)]
    found.extend(
        _held(path, name, node, OTHER_CAP) for name, node in _defined(tree, "")
    )
    return [docstring for docstring in found if docstring is not None]


def findings(fork: Mapping[str, str], tip: Mapping[str, str]) -> list[str]:
    """What fails the gate, one line each, from each changed file's text at the fork and at the
    tip by its path (a path a side lacks has no docstrings there): `PATH:NAME: N lines, cap C`,
    and a text that does not parse."""
    unread: list[str] = []
    old = _all(fork, "fork", unread)
    left = [doc for doc in _all(tip, "tip", unread) if doc.lines > doc.cap]
    claimed: set[int] = set()
    # Each pass claims for every docstring left before the next one starts, so that a looser
    # match never takes a fork docstring that a closer match of another docstring needs.
    for key in PASSES:
        keyed = _keyed(old, key)
        left = [
            doc
            for doc in left
            if not _claim(claimed, _as_long(old, keyed.get(key(doc), []), doc))
        ]
    return unread + [
        f"{doc.path}:{doc.name}: {doc.lines} lines, cap {doc.cap}" for doc in left
    ]


def checkout(root: Path) -> list[str]:
    """The gate's findings on the branch of the checkout ROOT, against its fork from
    `origin/BASE`; one line with the why when it cannot read the diff or the fork."""
    diff = diff_of(root)
    if diff.paths is None:
        return [f"the docstring gate could not read the branch's diff: {diff.why}"]
    paths = [path for path in diff.paths if path.endswith(".py")]
    try:
        fork = fork_texts(root, git_line(root, "merge-base", diff.base, "HEAD"), paths)
    except Unread as unread:
        return [
            f"the docstring gate could not read the fork from {diff.base}: {unread}"
        ]
    return findings(fork, tip_texts(root, paths))


def fork_texts(root: Path, fork: str, paths: Sequence[str]) -> dict[str, str]:
    """The text of each of PATHS at the commit FORK, read in one `git cat-file --batch`; a path
    the fork does not have is left out. Unread when git fails or a path holds a line break."""
    if any("\n" in path for path in paths):
        raise Unread(
            "git cat-file: a path holds a line break, which --batch cannot ask for"
        )
    asked = "".join(f"{fork}:{path}\n" for path in paths).encode()
    try:
        ran = subprocess.run(
            ["git", "-C", str(root), "cat-file", "--batch"],
            input=asked,
            capture_output=True,
            check=False,
            timeout=60,
            env=own(os.environ),
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Unread(f"git cat-file: {error}") from error
    if ran.returncode:
        said = ran.stderr.decode(errors="replace").strip().splitlines()
        raise Unread(f"git cat-file: {(said or [f'exit {ran.returncode}'])[-1]}")
    return dict(_objects(ran.stdout, paths))


def tip_texts(root: Path, paths: Sequence[str]) -> dict[str, str]:
    """The text of each of PATHS in the worktree ROOT; a path with no file there is left out."""
    return {
        path: (root / path).read_text(encoding="utf-8")
        for path in paths
        if (root / path).is_file()
    }


def _objects(out: bytes, paths: Sequence[str]) -> Iterator[tuple[str, str]]:
    """Each path of PATHS with its text, from the output OUT of `git cat-file --batch`, which
    gives `OID TYPE SIZE`, the bytes and a line break for each, or `NAME missing`."""
    at = 0
    for path in paths:
        end = out.index(b"\n", at)
        header = out[at:end].split()
        at = end + 1
        if header[-1] == b"missing":
            continue
        size = int(header[2])
        yield path, out[at : at + size].decode("utf-8")
        at += size + 1


def _all(texts: Mapping[str, str], side: str, unread: list[str]) -> list[Docstring]:
    """The docstrings of every text of TEXTS in the order of their paths; a text that does not
    parse adds its line to UNREAD, which names the SIDE it was read on."""
    found: list[Docstring] = []
    for path in sorted(texts):
        try:
            found.extend(docstrings(path, texts[path]))
        except SyntaxError as error:
            unread.append(
                f"{path}: the {side}'s text does not parse: {error.msg}, line {error.lineno}"
            )
    return found


def _defined(node: ast.AST, prefix: str) -> Iterator[tuple[str, Definition]]:
    """Each class and function under NODE at any depth, with its name qualified by PREFIX and
    by each class or function it is inside, in the order of its lines."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            name = f"{prefix}{child.name}"
            yield name, child
            yield from _defined(child, f"{name}.")
        else:
            yield from _defined(child, prefix)


def _held(
    path: str, name: str, node: ast.Module | Definition, cap: int
) -> Docstring | None:
    """The docstring of NODE, a module, a class or a function, or None when it has none."""
    text = ast.get_docstring(node, clean=True)
    if text is None:
        return None
    return Docstring(path, name, text, len(text.splitlines()), cap)


def _same(doc: Docstring) -> tuple[str, ...]:
    """The key of the first pass: the same file, name and text."""
    return doc.path, doc.name, doc.text


def _moved(doc: Docstring) -> tuple[str, ...]:
    """The key of the second pass: the same text, in a docstring of the same cap."""
    return doc.text, str(doc.cap)


def _named(doc: Docstring) -> tuple[str, ...]:
    """The key of the last pass: the same file and name, which `_as_long` holds to a docstring
    as long or longer."""
    return doc.path, doc.name


# The passes of `findings`, from the closest match to the loosest.
PASSES = (_same, _moved, _named)


def _keyed(
    old: list[Docstring], key: Callable[[Docstring], tuple[str, ...]]
) -> dict[tuple[str, ...], list[int]]:
    """The index of each of the fork's docstrings OLD under its KEY."""
    keyed: dict[tuple[str, ...], list[int]] = {}
    for index, doc in enumerate(old):
        keyed.setdefault(key(doc), []).append(index)
    return keyed


def _as_long(old: list[Docstring], candidates: list[int], doc: Docstring) -> list[int]:
    """The fork's docstrings of CANDIDATES that are as long as DOC or longer."""
    return [index for index in candidates if old[index].lines >= doc.lines]


def _claim(claimed: set[int], candidates: list[int]) -> bool:
    """Whether one of CANDIDATES, the fork's docstrings that may let a docstring of the tip
    through, is not yet in CLAIMED; the first such one is then claimed."""
    free = next((index for index in candidates if index not in claimed), None)
    if free is None:
        return False
    claimed.add(free)
    return True
