"""The budget of Lem's test functions, and what a branch over it reads.

A test function is a `def` or an `async def`, at any depth, whose name starts with `test_`, in a
`.py` file under a folder, found by `ast`: a line inside a string is no function, and a
parametrized function counts once, whatever its rows. `count` gives the count of a folder, and
`finding` gives what fails the gates level when the count is over `BUDGET`, with the two ways
out: remove tests that the rules of a test give no place, or the owner raises the budget. It
reads only the folder it is given, so the gates' case counts the checkout's `tests/` and a unit
case a folder of its own. Lem's own suite has this budget; a repository that adopts Lem gets none.
"""

import ast
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

# The most test functions Lem's suite may hold: 1,181, the owner's raise by 5 from his approved
# start of 1,176 (2026-12-18). Anyone lowers it in any commit. It goes up only on the owner's
# word: the task's session logs it with `lem decisions log SLUG --by owner` and its proof, and
# the repair builder then raises it to his number, with a line under `## The bar` that names
# that decision.
BUDGET = 1181
PREFIX = "test_"
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def count(folder: Path) -> int:
    """The test functions of each `.py` file under FOLDER, at any depth of each file."""
    return sum(
        isinstance(node, FUNCTIONS) and node.name.startswith(PREFIX)
        for path in sorted(folder.rglob("*.py"))
        for node in ast.walk(ast.parse(path.read_bytes(), filename=str(path)))
    )


def finding(folder: Path, budget: int = BUDGET) -> str:
    """What fails the gates level when FOLDER holds more test functions than BUDGET, with the
    two ways out; empty when the count is at or under it."""
    found = count(folder)
    if found <= budget:
        return ""
    return (
        f"{found:,} test functions, budget {budget:,}: remove {found - budget:,} or more tests "
        "that the rules of a test give no place, with one line for each file under `## The bar` "
        "(`- PATH: N tests removed, REASON`), or wait for the owner to raise `BUDGET` in "
        "tests/budget.py"
    )
