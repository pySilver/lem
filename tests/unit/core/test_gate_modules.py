"""The two gates of Lem's own suite, each on facts of its own.

`tests/budget.py` counts the test functions of a folder by `ast` and fails past its budget with
the count and the budget. `tests/docstrings.py` fails a docstring over its cap that the branch
adds or makes longer, and lets through one that the fork held: kept, moved, or renamed.
"""

from typing import TYPE_CHECKING

import pytest

import budget
import docstrings

if TYPE_CHECKING:
    from pathlib import Path

# Four test functions that only `ast` finds as such: nested in a test, async and in a class; a
# helper and a line in a string count none. A fifth is in a folder below, and a file that is not
# Python counts none.
TRICKY = '''
def test_a():
    def test_inner():
        pass

async def test_b():
    pass

class TestC:
    def test_c(self):
        pass

def helper():
    pass

TEXT = """
def test_in_a_string():
    pass
"""
'''
PLAIN = 1183


def _lines(count: int) -> str:
    return "\n".join(f"line {number}" for number in range(1, count + 1))


def _module(doc: str, body: str = "") -> str:
    return f'"""{doc}"""\n\n{body}'


def _function(name: str, doc: str) -> str:
    return f'def {name}():\n    """{doc}"""\n\n\n'


NINE = _lines(9)
FIVE = _lines(5)
LONG_MODULE = _module(_lines(55), _function("kept", NINE))


def test_the_budget_counts_test_functions_by_ast_and_fails_past_it(
    tmp_path: Path,
) -> None:
    (tmp_path / "tricky.py").write_text(TRICKY)
    (tmp_path / "below").mkdir()
    (tmp_path / "below" / "test_d.py").write_text("def test_d():\n    pass\n")
    (tmp_path / "notes.txt").write_text("def test_e():\n    pass\n")
    plain = "".join(f"def test_{number}():\n    pass\n" for number in range(PLAIN))
    (tmp_path / "plain.py").write_text(plain)
    assert budget.count(tmp_path) == PLAIN + 5
    assert budget.finding(tmp_path, 1188) == ""
    assert budget.finding(tmp_path, 1176).startswith(
        "1,188 test functions, budget 1,176"
    )


@pytest.mark.parametrize(
    ("fork", "tip", "failed"),
    [
        pytest.param(
            {"src/put.py": LONG_MODULE},
            {"src/put.py": LONG_MODULE + _function("h", NINE) + _function("g", FIVE)},
            ["src/put.py:h: 9 lines, cap 5"],
            id="new-nine-beside-a-kept-fifty-five",
        ),
        pytest.param(
            {},
            {"src/new.py": _module(_lines(16))},
            ["src/new.py:<module>: 16 lines, cap 15"],
            id="new-module",
        ),
        pytest.param(
            {"src/old/review_sent.py": LONG_MODULE},
            {"src/new/review_sent.py": LONG_MODULE},
            [],
            id="moved-file",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("g", NINE)},
            [],
            id="renamed-function",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("f", NINE) + _function("g", NINE)},
            ["a.py:g: 9 lines, cap 5"],
            id="copied-function",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("g", NINE) + _function("f", NINE)},
            ["a.py:g: 9 lines, cap 5"],
            id="copied-above-its-original",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("f", _lines(10))},
            ["a.py:f: 10 lines, cap 5"],
            id="made-longer",
        ),
    ],
)
def test_a_docstring_over_its_cap_fails_unless_the_fork_held_it(
    fork: dict[str, str], tip: dict[str, str], failed: list[str]
) -> None:
    assert docstrings.findings(fork, tip) == failed
