"""A review can name an existing test by mistake. Only a test, row or check absent
from the file on the branch's base can go without another read.
"""

import ast
from typing import TYPE_CHECKING

from lem.model.landing import trim_imports, trim_rows, trim_tests

if TYPE_CHECKING:
    from lem.records.landing.review import OutOfReach


def new_row(node: trim_tests.Test, row: str) -> bool:
    """Only explicit ids on a literal table let us rule out an existing row."""
    tables = [
        trim_rows.table_of(one)
        for one in node.decorator_list
        if isinstance(one, ast.Call)
        and trim_rows.called_name(one) == trim_rows.PARAMETRIZE
    ]
    if len(tables) != 1 or not tables[0]:
        return False
    ids = {trim_rows.id_of(element) for element in tables[0]}
    if None in ids or len(ids) != len(tables[0]):
        return False
    return row not in ids


def absent(
    rows: trim_tests.Rows, places: list[trim_tests.Place], entry: OutOfReach
) -> bool:
    """Compare the exact test, its row id or the first line of its named check.
    Ambiguous names need a read."""
    hits = trim_tests.in_class(places, *trim_tests.parts_of(entry.test))
    if not hits:
        return True
    if len(hits) != 1:
        return False
    row = trim_rows.row_of(entry.test)
    if row is not None:
        return new_row(hits[0], row)
    if entry.check is None:
        return False
    lines = trim_tests.span(hits[0])
    return entry.check.split() not in (rows[at].split() for at in lines)


def added(base: bytes | None, entries: tuple[OutOfReach, ...]) -> bool:
    """An absent file is new. A file we cannot parse proves nothing."""
    if base is None:
        return True
    parsed = trim_imports.parsed(base)
    if parsed is None:
        return False
    rows, tree = parsed
    places = trim_tests.tests_in(tree)
    return all(absent(rows, places, entry) for entry in entries)
