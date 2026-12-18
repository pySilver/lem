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
SECOND = (OutOfReach(criterion=2, path=CASES, test="test_two"),)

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


def trimmed(old: str, new: str | None, named: tuple[OutOfReach, ...] = SECOND) -> bool:
    after = None if new is None else new.encode()
    return trim_lines.tests_trimmed(old.encode(), after, named)


def test_a_check_whose_first_line_starts_two_statements_is_no_check_to_take() -> None:
    case = "def test_both():\n    x = 1\n    assert (\n        x == 1\n    )\n"
    old = f"{case}    assert (\n        x != 2\n    )\n"
    named = (OutOfReach(criterion=2, path=CASES, test="test_both", check="assert ("),)
    assert not trimmed(old, "def test_both():\n    x = 1\n", named), "both checks"
    assert not trimmed(old, case, named), "the second check alone"
    held = "def test_both():\n    with c:\n        assert b\n    assert d\n"
    within = (OutOfReach(criterion=2, path=CASES, test="test_both", check="with c:"),)
    left = "def test_both():\n    assert d\n"
    assert not trimmed(held, left, within), "a check that holds another"


@pytest.mark.parametrize(
    ("old", "new", "test", "kept"),
    [
        pytest.param(TOP, TOP.replace(ROW, ""), ROW_ENTRY, True, id="the-row-alone"),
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
