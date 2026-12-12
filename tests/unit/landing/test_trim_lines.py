"""What a trim of one test file may take (`model/landing/trim_lines.py`), an input of review 1 of
tests-only-for-a-break-worth-catching: a named check whose first line starts two statements of
the case, or that holds an assertion, is no check a trim can take."""

from lem.model.landing import trim_lines
from lem.records.landing.review import OutOfReach

CASES = "tests/test_card.py"
SECOND = (OutOfReach(criterion=2, path=CASES, test="test_two"),)


def trimmed(old: str, new: str, named: tuple[OutOfReach, ...] = SECOND) -> bool:
    return trim_lines.tests_trimmed(old.encode(), new.encode(), named)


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
