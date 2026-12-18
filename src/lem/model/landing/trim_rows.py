"""The row of a table test that a review names as `test_x[ID]` (`trim_tests.py`): the one
`pytest.param(..., id="ID")` in the list literal of a `parametrize` of `test_x`, on lines no
other element shares, so that its lines go alone and the test stays. A row of a list named
elsewhere, or one that shares a line, is no row a trim can take.
"""

import ast
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.landing.review import OutOfReach

type Rows = tuple[str, ...]
type Test = ast.FunctionDef | ast.AsyncFunctionDef

OPEN = "["
CLOSE = "]"
PARAMETRIZE = "parametrize"
ARGVALUES = "argvalues"
ROW_CALL = "param"
ROW_ID = "id"
COMMA = b","
COMMENT = b"#"


def row_of(test: str) -> str | None:
    """The id of the row a test's name gives (`new` of `test_x[new]`); None for a name with
    no `[`, which names its test whole."""
    _, bracket, held = test.partition(OPEN)
    return held.removesuffix(CLOSE) if bracket else None


def whole(entry: OutOfReach) -> bool:
    """Whether an entry names its test whole: no check in it and no row of it."""
    return entry.check is None and row_of(entry.test) is None


def table_of(decorator: ast.expr) -> list[ast.expr]:
    """The elements of the list literal of a `parametrize` decorator; none for another."""
    if not isinstance(decorator, ast.Call):
        return []
    called = decorator.func
    if not isinstance(called, ast.Attribute) or called.attr != PARAMETRIZE:
        return []
    keyed = [one.value for one in decorator.keywords if one.arg == ARGVALUES]
    given = [*decorator.args[1:2], *keyed]
    lists = [one for one in given if isinstance(one, ast.List)]
    return [one for listed in lists for one in listed.elts]


def called_name(element: ast.Call) -> str | None:
    """The name a call calls: `param` of `pytest.param` or of `param`."""
    called = element.func
    if isinstance(called, ast.Attribute):
        return called.attr
    return called.id if isinstance(called, ast.Name) else None


def id_of(element: ast.expr) -> str | None:
    """The `id` of a `pytest.param` with a string id; None for another element."""
    if not isinstance(element, ast.Call) or called_name(element) != ROW_CALL:
        return None
    ids = [one.value for one in element.keywords if one.arg == ROW_ID]
    held = ids[0] if len(ids) == 1 else None
    if not isinstance(held, ast.Constant) or not isinstance(held.value, str):
        return None
    return held.value


def alone(rows: Rows, element: ast.expr) -> bool:
    """Whether an element's lines hold nothing else: spaces before it, and after it at most a
    comma and a comment (`ast` counts columns in UTF-8 bytes)."""
    first = rows[element.lineno - 1].encode()
    last = rows[(element.end_lineno or element.lineno) - 1].encode()
    tail = last[element.end_col_offset :].strip().removeprefix(COMMA).strip()
    before = first[: element.col_offset]
    return not before.strip() and (not tail or tail.startswith(COMMENT))


def row_block(rows: Rows, node: Test, row: str) -> frozenset[int] | None:
    """The lines of the row `row` of a test, counted from 0; None when no element or two of
    its tables have that id, or when the row shares a line."""
    tables = (table_of(one) for one in node.decorator_list)
    hits = [one for table in tables for one in table if id_of(one) == row]
    if len(hits) != 1 or not alone(rows, hits[0]):
        return None
    hit = hits[0]
    return frozenset(range(hit.lineno - 1, hit.end_lineno or hit.lineno))
