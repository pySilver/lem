"""What a trim of one test file may take (`model/landing/trim_lines.py`): a named check whose
first line starts two statements of the case, or that holds an assertion, is no check a trim
can take; an entry `test_x[ID]` takes only its row, a `pytest.param(..., id="ID")` on lines of
its own in the list literal of the test's `parametrize`, and never the test, its class or its
file."""

from textwrap import indent

import pytest

from lem.model.landing import trim_lines
from lem.records.landing.review import OutOfReach

CASES = "tests/test_card.py"
CASE = "def test_both():\n    x = 1\n    assert (\n        x == 1\n    )\n"
TWO_CHECKS = f"{CASE}    assert (\n        x != 2\n    )\n"
HELD = "def test_both():\n    with c:\n        assert b\n    assert d\n"
LEFT = "def test_both():\n    assert d\n"
ADDED = f"{LEFT}    assert b\n"

# A table test with a row of the base, `base`, and the row the review named, `new`.
ROW = """\
        pytest.param(
            2,
            id="new",
        ),
"""
TABLE = f"""\
@pytest.mark.parametrize(
    "value",
    [
        pytest.param(1, id="base"),
{ROW}    ],
)
def test_x(value: int) -> None:
    assert value
"""
FILE = f"import pytest\n\n\n{TABLE}"
OTHER = "\n\ndef test_y() -> None:\n    assert True\n"
TOP = f"{FILE}{OTHER}"
IN_CART = indent(TABLE, "    ")
# A class that keeps a test of its own when its table test goes, and one that holds only it.
CART = (
    f"class TestCart:\n{IN_CART}\n    def test_w(self) -> None:\n        assert True\n"
)
CLASS = f"import pytest\n\n\n{CART}{OTHER}"
LONE = f'class TestCart:\n    """The cart."""\n\n{IN_CART}'
LONE_CLASS = f"import pytest\n\n\n{LONE}{OTHER}"
BOTH = '        pytest.param(1, id="base"), pytest.param(2, id="new"),\n'
ONE_LINE = TOP.replace(f'        pytest.param(1, id="base"),\n{ROW}', BOTH)
NEW = '    pytest.param(2, id="new"),\n'
NAMED = f"""\
import pytest

ROWS = [
    pytest.param(1, id="base"),
{NEW}]


@pytest.mark.parametrize("value", ROWS)
def test_x(value: int) -> None:
    assert value
"""
# The named row before a row of the base, each on lines of its own and opened by the same
# `pytest.param(`, with more text before the table than after it.
HELPERS = "".join(
    f"def helper_{at}() -> int:\n    return {at}\n\n\n" for at in range(6)
)
FIRST = f"""\
import pytest


{HELPERS}@pytest.mark.parametrize(
    "value",
    [
{ROW}        pytest.param(
            1,
            id="base",
        ),
    ],
)
def test_x(value: int) -> None:
    assert value
"""
ROW_ENTRY = "test_x[new]"
CART_ENTRY = "TestCart::test_x[new]"
INHERITED = "\n\nclass TestAdapter(SharedChecks):\n    pass\n"


def trimmed(
    old: str, new: str | None, named: tuple[OutOfReach, ...], base: str | None = None
) -> bool:
    after = None if new is None else new.encode()
    before = None if base is None else base.encode()
    return trim_lines.tests_trimmed(old.encode(), after, named, base=before)


def entry(test: str, check: str | None = None) -> OutOfReach:
    return OutOfReach(criterion=2, path=CASES, test=test, check=check)


@pytest.mark.parametrize(
    ("base", "old", "new", "named", "kept"),
    [
        pytest.param(
            None,
            TWO_CHECKS,
            "def test_both():\n    x = 1\n",
            entry("test_both", "assert ("),
            False,
            id="both-checks",
        ),
        pytest.param(
            None,
            TWO_CHECKS,
            CASE,
            entry("test_both", "assert ("),
            False,
            id="second-check-alone",
        ),
        pytest.param(
            None,
            HELD,
            LEFT,
            entry("test_both", "with c:"),
            False,
            id="holds-another-check",
        ),
        pytest.param(
            LEFT, ADDED, LEFT, entry("test_both", "assert b"), True, id="new-check"
        ),
        pytest.param(
            ADDED, ADDED, LEFT, entry("test_both", "assert b"), False, id="base-check"
        ),
        pytest.param(
            FILE.replace(ROW, ""),
            FILE,
            FILE.replace(ROW, ""),
            entry(ROW_ENTRY),
            True,
            id="new-row",
        ),
        pytest.param(
            FILE, FILE, FILE.replace(ROW, ""), entry(ROW_ENTRY), False, id="base-row"
        ),
        pytest.param(
            NAMED,
            FILE,
            FILE.replace(ROW, ""),
            entry(ROW_ENTRY),
            False,
            id="indirect-base-rows",
        ),
        pytest.param(
            FILE.replace('id="new"', "id=name"),
            FILE,
            FILE.replace(ROW, ""),
            entry(ROW_ENTRY),
            False,
            id="dynamic-base-id",
        ),
        pytest.param(None, FILE, None, entry("test_x"), True, id="new-file"),
        pytest.param("", FILE, None, entry("test_x"), False, id="existing-file"),
    ],
)
def test_only_a_new_unambiguous_entry_may_go(
    base: str | None, old: str, new: str | None, named: OutOfReach, *, kept: bool
) -> None:
    assert trimmed(old, new, (named,), base) is kept


@pytest.mark.parametrize(
    ("old", "new", "test", "kept"),
    [
        pytest.param(TOP, TOP.replace(ROW, ""), ROW_ENTRY, True, id="the-row-alone"),
        pytest.param(TOP, TOP.replace(ROW, ""), CART_ENTRY, False, id="no-such-class"),
        pytest.param(
            TOP + INHERITED, TOP.replace(ROW, ""), ROW_ENTRY, False, id="lost-subclass"
        ),
        pytest.param(
            FILE + INHERITED, None, "test_x", False, id="subclass-in-the-lost-file"
        ),
        pytest.param(
            FILE, None, "TestCart::test_x", False, id="no-such-class-in-a-lost-file"
        ),
        pytest.param(
            CLASS,
            CLASS.replace(indent(ROW, "    "), ""),
            CART_ENTRY,
            True,
            id="the-row-alone-in-a-class",
        ),
        pytest.param(
            FIRST,
            FIRST.replace(ROW, ""),
            ROW_ENTRY,
            True,
            id="the-first-of-two-long-rows",
        ),
        pytest.param(
            TOP, TOP.replace(f"{TABLE}\n\n", ""), ROW_ENTRY, False, id="the-function"
        ),
        pytest.param(
            CLASS,
            CLASS.replace(f"{IN_CART}\n", ""),
            CART_ENTRY,
            False,
            id="the-function-in-a-class",
        ),
        pytest.param(
            LONE_CLASS,
            LONE_CLASS.replace(f"{LONE}\n\n", ""),
            CART_ENTRY,
            False,
            id="the-class",
        ),
        pytest.param(FILE, None, ROW_ENTRY, False, id="the-file"),
        pytest.param(
            ONE_LINE,
            ONE_LINE.replace(BOTH, ""),
            ROW_ENTRY,
            False,
            id="two-rows-on-one-line",
        ),
        pytest.param(
            NAMED, NAMED.replace(NEW, ""), ROW_ENTRY, False, id="a-row-of-a-named-list"
        ),
        pytest.param(
            TOP,
            TOP.replace(f"{TABLE}\n\n", ""),
            "test_x[gone]",
            False,
            id="an-id-of-no-row",
        ),
    ],
)
def test_a_row_entry_takes_its_row_alone(
    old: str, new: str | None, test: str, *, kept: bool
) -> None:
    named = (OutOfReach(criterion=1, path=CASES, test=test),)
    assert trimmed(old, new, named) is kept
