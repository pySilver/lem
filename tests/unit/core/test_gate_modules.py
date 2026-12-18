"""The test budget of Lem's own suite, on facts of its own: `tests/budget.py` counts the test
functions of a folder by `ast` and fails past its budget with the count and the budget.
"""

from typing import TYPE_CHECKING

import budget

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
