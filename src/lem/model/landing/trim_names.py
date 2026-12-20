"""What only a trimmed test used, which the trim may take beside it (`trim_lines.py`): ruff's
F401 and F841 fail a file that keeps an import or a local nobody uses, and a class or an `if`
with no statement left does not parse.

A name goes when a line of the older text used it and no line of the newer names it, a string
of it too (a fixture in `usefixtures`, an annotation in quotes). What binds only such names may
go whole: an import (`trim_imports.py` writes each one name a line), a helper function or class
with no test in it, a constant of the file and a local of a check that a trim removes, each with
no call in its value or its decorators, so that none had an effect the kept tests rely on. A
class or an `if` goes whole when each statement in it goes or does nothing.
"""

import ast
import re
from typing import TYPE_CHECKING, NamedTuple

from lem.model.landing import trim_imports, trim_tests

if TYPE_CHECKING:
    from collections.abc import Iterator

ASSIGNS = (ast.Assign, ast.AnnAssign)
HOLDERS = (ast.ClassDef, ast.If)
USES = (ast.Load, ast.Del)
WORD = re.compile(r"[A-Za-z_]\w*")


def used(tree: ast.AST) -> set[str]:
    """The names a tree reads, its parameters among them (a fixture is one)."""
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, USES):
            names.add(node.id)
        elif isinstance(node, ast.arg):
            names.add(node.arg)
    return names


def named_in(tree: ast.AST) -> set[str]:
    """The names a tree reads, and each word of its strings."""
    names = used(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            names.update(WORD.findall(node.value))
    return names


def no_call(expression: ast.expr | None) -> bool:
    """Whether a value calls nothing, so that it has no effect."""
    if expression is None:
        return True
    nodes = ast.walk(expression)
    return not any(isinstance(one, ast.Call) for one in nodes)


def helper(node: trim_tests.Test | ast.ClassDef) -> frozenset[str]:
    """The name of a function or a class that is no test, holds none, and has no decorator
    that calls (`pytest.fixture(autouse=True)` acts on the kept tests); empty for another."""
    tests = trim_tests.named_tests(node.body, None)
    test_like = node.name.startswith(trim_tests.PREFIX) or any(tests)
    if test_like or not all(no_call(one) for one in node.decorator_list):
        return frozenset()
    return frozenset((node.name,))


def bound(node: ast.stmt) -> frozenset[str]:
    """The names a statement binds when it binds them only: an import, a function or a class
    with no test, or an assignment of names with no call; empty for any other."""
    if isinstance(node, trim_imports.IMPORTS):
        return frozenset(
            (one.asname or one.name).partition(".")[0] for one in node.names
        )
    if isinstance(node, (*trim_tests.DEFS, ast.ClassDef)):
        return helper(node)
    if not isinstance(node, ASSIGNS) or not no_call(node.value):
        return frozenset()
    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
    names = [one.id for one in targets if isinstance(one, ast.Name)]
    return frozenset(names) if len(names) == len(targets) else frozenset()


def inner(node: ast.stmt) -> list[ast.stmt]:
    """The statements a class or an `if` holds."""
    return [*getattr(node, "body", []), *getattr(node, "orelse", [])]


def quiet(node: ast.stmt) -> bool:
    """Whether a statement does nothing: `pass`, or a string such as a docstring."""
    if not isinstance(node, ast.Expr):
        return isinstance(node, ast.Pass)
    held = node.value
    return isinstance(held, ast.Constant) and isinstance(held.value, str)


class Beside(NamedTuple):
    """What a trim may take beside the named blocks: the names no line of the newer text
    names, and the named tests whole."""

    dropped: frozenset[str]
    named: frozenset[ast.stmt]


def emptied(beside: Beside, node: ast.stmt) -> bool:
    """A trim must empty the class or conditional itself. An empty body proves nothing."""
    if not isinstance(node, HOLDERS):
        return False
    held = [one for one in inner(node) if not quiet(one)]
    return bool(held) and all(goes(beside, one) for one in held)


def goes(beside: Beside, node: ast.stmt) -> bool:
    """Whether a statement may go: a named test, what binds only names that went, or a class
    or an `if` that the trim empties."""
    if isinstance(node, ast.ClassDef) and node.bases:
        return False
    names = bound(node)
    if node in beside.named or (names and names <= beside.dropped):
        return True
    return emptied(beside, node)


def walked(body: list[ast.stmt]) -> Iterator[ast.stmt]:
    """Each statement of a file outside its functions and classes: in an `if` too."""
    for node in body:
        yield node
        if isinstance(node, ast.If):
            yield from walked(inner(node))
