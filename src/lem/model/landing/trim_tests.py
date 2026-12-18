"""The lines of a Python test file that a trim may remove (`trim_lines.py`): the named test
whole, from its decorators to its last line, with the blank lines around it; for a case that
stands under two criteria, only the named check, the one statement in the test whose first
line is `OutOfReach.check` and that holds no assertion; or, for an entry `test_x[ID]`, only
the lines of that row of the table test (`trim_rows.py`). A test is a function `test*` at the
top of the file or in a class there. What only the trimmed test used is `trim_names.py`'s.
"""

import ast
from typing import TYPE_CHECKING

from lem.model.landing import trim_rows

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from lem.records.landing.review import OutOfReach

type Rows = tuple[str, ...]
type Block = frozenset[int]
type Test = ast.FunctionDef | ast.AsyncFunctionDef
# A test as a file holds it: its class (None at the top of the file) and its function.
type Place = tuple[str | None, Test]
# The lines that go whole or not at all, one block for each entry, and the blank lines that
# may go beside them.
type Blocks = tuple[tuple[Block, ...], Block]

DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
PREFIX = "test"
MODULE = ".py"


def named_tests(body: list[ast.stmt], owner: str | None) -> Iterator[Place]:
    """The functions `test*` among the statements of a file or a class."""
    for node in body:
        if isinstance(node, DEFS) and node.name.startswith(PREFIX):
            yield owner, node


def tests_in(tree: ast.Module) -> list[Place]:
    """Each test of a file: a function `test*` at its top or in a class there."""
    places = list(named_tests(tree.body, None))
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            places.extend(named_tests(node.body, node.name))
    return places


def kept_part(part: str) -> bool:
    """A part of a test's name that is no file's path."""
    return bool(part) and not part.endswith(MODULE)


def parts_of(test: str) -> tuple[str | None, str]:
    """The class and the function a test's name gives (`test_x`, `Case::test_x[a]`,
    `Case.test_x`, `tests/x.py::test_x`); the class is None when it names none. The row of
    `[a]` is `trim_rows.row_of`'s."""
    bare = test.partition("[")[0]
    parts = list(filter(kept_part, bare.split("::")))
    if len(parts) == 1:
        parts = parts[0].split(".")
    if not parts:
        return None, ""
    owner = parts[-2] if len(parts) > 1 else None
    return owner, parts[-1]


def in_class(places: list[Place], owner: str | None, name: str) -> list[Test]:
    """The tests of that name in that class, or at the top of the file for None."""
    wanted = (owner, name)
    return [node for held, node in places if (held, node.name) == wanted]


def found(places: list[Place], test: str) -> Test | None:
    """The one test of the file that `test` names, in its class when the file has that class,
    else at the top of the file, the test that holds the row of a row entry; None when it
    names none or two."""
    owner, name = parts_of(test)
    owned = in_class(places, owner, name) if owner else []
    chosen = owned or in_class(places, None, name)
    return chosen[0] if len(chosen) == 1 else None


def span(node: ast.stmt) -> range:
    """The lines of a statement, its decorators too, counted from 0."""
    decorated: list[ast.expr] = []
    if isinstance(node, (*DEFS, ast.ClassDef)):
        decorated = node.decorator_list
    first = min([node.lineno, *(one.lineno for one in decorated)])
    return range(first - 1, node.end_lineno or node.lineno)


def blank(rows: Rows, at: int) -> bool:
    """Whether line `at` is in the file and holds nothing but spaces."""
    return 0 <= at < len(rows) and not rows[at].strip()


def blanks_around(rows: Rows, lines_of: range) -> Block:
    """The blank lines right before and right after a span."""
    near: set[int] = set()
    before = lines_of.start - 1
    while blank(rows, before):
        near.add(before)
        before -= 1
    after = lines_of.stop
    while blank(rows, after):
        near.add(after)
        after += 1
    return frozenset(near)


def holds_assert(node: ast.stmt) -> bool:
    """Whether a statement holds an assertion inside it (`ast.walk` gives the statement
    first)."""
    inside = list(ast.walk(node))[1:]
    return any(isinstance(one, ast.Assert) for one in inside)


def first_words(rows: Rows, statement: ast.stmt) -> list[str]:
    """The words of a statement's first line."""
    return rows[span(statement).start].split()


def check_block(rows: Rows, node: Test, check: str) -> Block | None:
    """The lines of the one statement in a test whose first line is `check`; None when none
    is, when two are, since the name of the check does not tell which one goes, or when it
    holds an assertion, which may be the check of another criterion."""
    wanted = check.split()
    # `ast.walk` gives the test first, and it is no check of itself.
    walked = list(ast.walk(node))[1:]
    statements = [one for one in walked if isinstance(one, ast.stmt)]
    hits = [one for one in statements if first_words(rows, one) == wanted]
    if len(hits) != 1 or holds_assert(hits[0]):
        return None
    return frozenset(span(hits[0]))


def entry_block(rows: Rows, places: list[Place], entry: OutOfReach) -> Blocks | None:
    """The block of one entry and the blank lines that may go beside it; None when the entry
    names no test of the file, no check of it, or no row of it (a row entry with a check
    names none)."""
    node = found(places, entry.test)
    if node is None:
        return None
    row = trim_rows.row_of(entry.test)
    if row is not None:
        lines_of = None if entry.check else trim_rows.row_block(rows, node, row)
        return None if lines_of is None else ((lines_of,), frozenset())
    if entry.check is not None:
        block = check_block(rows, node, entry.check)
        return None if block is None else ((block,), frozenset())
    lines_of = span(node)
    return (frozenset(lines_of),), blanks_around(rows, lines_of)


def blocks_of(
    rows: Rows, places: list[Place], named: Iterable[OutOfReach]
) -> Blocks | None:
    """The blocks of every entry, and the blank lines beside them; None when one entry names
    no test or check of the file."""
    whole: tuple[Block, ...] = ()
    loose: Block = frozenset()
    for entry in named:
        one = entry_block(rows, places, entry)
        if one is None:
            return None
        whole = (*whole, *one[0])
        loose = loose | one[1]
    return whole, loose


def all_named(places: list[Place], named: Iterable[OutOfReach]) -> bool:
    """Whether the file holds tests, and the entries name each one whole: never by a row."""
    entire = [one.test for one in named if trim_rows.whole(one)]
    whole = {found(places, test) for test in entire}
    left = [node for _, node in places if node not in whole]
    return bool(places) and not left
