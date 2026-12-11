"""What a trim of one test file may take (`model/landing/trim_lines.py`), the inputs of review 1
of tests-only-for-a-break-worth-catching: beside the test it names, a trim takes what only that
test used (an import, a name of a `from` import, a helper, a class it empties, a local of a check
it removes), or ruff's F401 and F841 fail the trimmed file; and a named check whose first line
starts two statements of the case, or that holds an assertion, is no check a trim can take."""

from lem.model.landing import trim_lines
from lem.records.landing.review import OutOfReach

CASES = "tests/test_card.py"
SECOND = (OutOfReach(criterion=2, path=CASES, test="test_two"),)
KEPT = "def test_one():\n    assert b\n"
NAMED = "def test_two():\n    assert d\n"


def trimmed(old: str, new: str, named: tuple[OutOfReach, ...] = SECOND) -> bool:
    return trim_lines.tests_trimmed(old.encode(), new.encode(), named)


def test_a_trim_takes_what_only_the_named_test_used() -> None:
    lines = f"from a import b\nfrom c import d\n\n\n{KEPT}\n\n{NAMED}"
    assert trimmed(lines, f"from a import b\n\n\n{KEPT}"), "an import line"
    names = f"from a import b, d\n\n\n{KEPT}\n\n{NAMED}"
    assert trimmed(names, f"from a import b\n\n\n{KEPT}"), "a name of a from import"
    helper = "def made():\n    return 2\n"
    made = "def test_two():\n    assert made()\n"
    used = f"from a import b\n\n\n{helper}\n\n{KEPT}\n\n{made}"
    assert trimmed(used, f"from a import b\n\n\n{KEPT}"), "a helper"
    typed = (
        "from typing import TYPE_CHECKING\n\nif TYPE_CHECKING:\n    from c import d\n"
    )
    hinted = f"from a import b\n{typed}\n\n{KEPT}\n\n{NAMED}"
    assert trimmed(hinted, f"from a import b\n\n\n{KEPT}"), (
        "an emptied `if` and its import"
    )
    owned = OutOfReach(criterion=2, path=CASES, test="Case::test_two")
    case = "class Case:\n    def test_two(self):\n        assert d\n"
    alone = f"from a import b\nfrom c import d\n\n\n{KEPT}\n\n{case}"
    assert trimmed(alone, f"from a import b\n\n\n{KEPT}", (owned,)), "an emptied class"
    local = "def test_both():\n    x = d\n    assert x\n    assert b\n"
    check = OutOfReach(criterion=2, path=CASES, test="test_both", check="assert x")
    both = f"from a import b\nfrom c import d\n\n\n{local}"
    kept = "def test_both():\n    assert b\n"
    assert trimmed(both, f"from a import b\n\n\n{kept}", (check,)), (
        "a local of the check"
    )
    # What a kept test still uses stays: a trim that takes it is no trim.
    assert not trimmed(f"from a import b, d\n\n\n{KEPT}\n\n{NAMED}", f"\n\n{KEPT}")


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
