"""A Python file as a trim reads it (`trim_lines.py`): each import with lines of its own written
one name a line, in both texts, so that a `from` import that loses the one name only a trimmed
test used loses a line and changes none, whatever form the file gave the import.
"""

import ast
from typing import TYPE_CHECKING, NamedTuple

from lem.model.landing import trim_tests

if TYPE_CHECKING:
    from collections.abc import Iterator

type Rows = trim_tests.Rows
type Imports = ast.Import | ast.ImportFrom

IMPORTS = (ast.Import, ast.ImportFrom)
COMMENT = "#"


class Lined(NamedTuple):
    """A Python file with each import written one name a line: its lines and its tree."""

    rows: Rows
    tree: ast.Module


def alias_line(node: Imports, alias: ast.alias) -> str:
    """One name of an import as an import of its own."""
    named = f"{alias.name} as {alias.asname}" if alias.asname else alias.name
    if isinstance(node, ast.Import):
        return f"import {named}"
    origin = "." * node.level + (node.module or "")
    return f"from {origin} import {named}"


def own_lines(rows: Rows, node: Imports) -> bool:
    """Whether the import's lines hold nothing else but a comment after it."""
    last = rows[(node.end_lineno or node.lineno) - 1]
    tail = last[node.end_col_offset :].strip()
    head = rows[node.lineno - 1][: node.col_offset]
    return not head.strip() and (not tail or tail.startswith(COMMENT))


def split_import(rows: Rows, node: Imports) -> Iterator[str]:
    """The lines of an import, one name a line, at its indent."""
    indent = rows[node.lineno - 1][: node.col_offset]
    for alias in node.names:
        yield f"{indent}{alias_line(node, alias)}\n"


def one_name_a_line(rows: Rows, tree: ast.Module) -> str:
    """The text with each import that has lines of its own written one name a line."""
    imports = (node for node in ast.walk(tree) if isinstance(node, IMPORTS))
    starts = {node.lineno - 1: node for node in imports if own_lines(rows, node)}
    written: list[str] = []
    at = 0
    while at < len(rows):
        node = starts.get(at)
        if node is None:
            written.append(rows[at])
            at += 1
        else:
            written.extend(split_import(rows, node))
            at = node.end_lineno or node.lineno
    return "".join(written)


def parsed(text: bytes) -> tuple[Rows, ast.Module] | None:
    """The lines and the tree of a file; None when it is not UTF-8 or not Python."""
    try:
        source = text.decode()
    except UnicodeDecodeError:
        return None
    try:
        tree = ast.parse(source)
    except SyntaxError, ValueError:
        return None
    return tuple(source.splitlines(keepends=True)), tree


def lined(text: bytes | None) -> Lined | None:
    """A file with its imports one name a line; None for a file that is not there, not UTF-8
    or not Python."""
    found = None if text is None else parsed(text)
    if found is None:
        return None
    written = one_name_a_line(*found)
    rows = tuple(written.splitlines(keepends=True))
    return Lined(rows=rows, tree=ast.parse(written))
