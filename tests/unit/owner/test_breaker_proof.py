"""The proof of criterion 4 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md` (the
breaker still stops a task that went alone) is a test file of its own
(`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 3): the criterion's test line runs
and lays `tests/unit/owner/test_alone_breaker.py`, which holds the breaker's case, and
`tests/unit/owner/test_lem_takes_options.py` no longer holds it. On the base of that plan the
case's file then fails at the part of the case the plan added, the owner's "busy", and at no
module of the other cases of the old file."""

import ast
from pathlib import Path

from lem.model.criteria import read

ROOT = Path(__file__).resolve().parents[3]
PLAN = "docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md"
OWN = "tests/unit/owner/test_alone_breaker.py"
OLD = "tests/unit/owner/test_lem_takes_options.py"
CASE = (
    "test_a_task_that_goes_alone_and_trips_the_breaker_holds_and_its_message_goes_out"
)
BREAKER = 4


def cases(name: str) -> set[str]:
    """The names of the functions at the top of a test file."""
    tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
    return {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}


def test_the_breaker_criterion_runs_and_lays_the_file_of_its_own_case() -> None:
    sheet = read.sheet_of((ROOT / PLAN).read_text(encoding="utf-8"), PLAN)
    (criterion,) = (each for each in sheet.criteria if each.number == BREAKER)
    (test,) = criterion.tests
    assert test.command.endswith(f" {OWN}")
    assert test.files[0] == OWN
    assert OLD not in test.files
    assert OLD not in test.command


def test_the_breaker_case_is_in_its_own_file_and_not_in_the_old_one() -> None:
    assert CASE in cases(OWN)
    assert CASE not in cases(OLD)
