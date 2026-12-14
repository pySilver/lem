"""The contract's mark (C099 of the merged list of 2026-12-08, part 2) and the reader of the
criteria that every rule of them reads through (X063, part 3)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import record
from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.criteria.read import sheet_of
from lem.records.approvals import Approval
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion, CriterionTest
from unit.criteria import world

if TYPE_CHECKING:
    from lem.records.approvals import Size

LINE = Criterion(
    number=1,
    text="Show the gift note of order 1042.",
    case=("1. The clerk exports the orders of May.",),
)
TEST = CriterionTest(command="python3 -m unittest tests.test_export", files=("t.py",))
APPROVED = Approval(
    number=1,
    at=world.EARLY,
    by="owner",
    size="full",
    why="a new column",
    digest="",
    criteria=(LINE,),
    load="40,000 orders a month.",
)


def mark_of(approval: Approval) -> str | None:
    """The contract's mark of a task whose newest approval is `approval`."""
    task = record(criteria=Criteria(approvals=(approval,))).task
    return contract.mark(task)


@pytest.mark.parametrize(
    ("approval", "moves"),
    [
        pytest.param(
            replace(
                APPROVED,
                criteria=(
                    replace(LINE, text=LINE.text.replace(" ", "   "), tests=(TEST,)),
                ),
            ),
            False,
            id="spaces-and-a-test-line-keep-it",
        ),
        pytest.param(
            replace(APPROVED, criteria=(replace(LINE, text="Hide the gift note."),)),
            True,
            id="a-changed-criterion-moves-it",
        ),
        pytest.param(
            replace(
                APPROVED,
                criteria=(replace(LINE, case=("1. The clerk exports June.",)),),
            ),
            True,
            id="a-changed-case-step-moves-it",
        ),
        pytest.param(
            replace(APPROVED, size="small"), True, id="a-changed-size-moves-it"
        ),
        pytest.param(
            replace(APPROVED, load="80,000 orders a month."),
            True,
            id="a-changed-load-moves-it",
        ),
    ],
)
def test_the_contract_mark(approval: Approval, *, moves: bool) -> None:
    before = mark_of(APPROVED)
    assert before is not None
    assert (mark_of(approval) != before) is moves


def documented(size: Size, criteria: tuple[Criterion, ...]) -> str:
    """The criteria section of `criteria` in the form `read.py` documents."""
    lines = ["## Acceptance criteria", "", f"Size: {size}, because a reason.", ""]
    for criterion in criteria:
        lines.append(f"{criterion.number}. {criterion.text}")
        lines.extend(f"   {step}" for step in criterion.case)
        lines.extend(
            f"   - test: `{test.command}` in "
            + ", ".join(f"`{name}`" for name in test.files)
            for test in criterion.tests
        )
        if criterion.no_test:
            lines.append(f"   - no test: {criterion.no_test}")
    return "\n".join(lines) + "\n"


def read(text: str) -> tuple[object, ...]:
    """The size and the criteria `sheet_of` reads in `text`, or the code of its refusal."""
    try:
        sheet = sheet_of(text, "plan.md")
    except Refusal as refusal:
        return (refusal.code,)
    return sheet.size, sheet.criteria


TWO = (
    replace(LINE, tests=(replace(TEST, files=("t.py", "u.py")),)),
    Criterion(
        number=2,
        text="An order with no note has an empty cell.",
        case=("1. Order 1043 has no note.", "2. Its cell is empty."),
        tests=(TEST,),
    ),
)
ONE = (Criterion(number=1, text="The README says receive.", no_test="one word."),)
FENCED = (
    documented("full", (LINE,))
    + "\n```text\n2. An example of a criterion.\n   - test: `x` in `y`\n```\n"
)
OUT_OF_ORDER = documented("full", TWO).replace("\n2. ", "\n3. ")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            documented("full", TWO), ("full", TWO), id="the-documented-form-reads-back"
        ),
        pytest.param(
            documented("small", ONE),
            ("small", ONE),
            id="the-fast-track-reads-back",
        ),
        pytest.param(FENCED, ("full", (LINE,)), id="a-fence-is-no-criterion"),
        pytest.param(
            OUT_OF_ORDER, ("criteria-form",), id="numbers-out-of-order-are-refused"
        ),
    ],
)
def test_the_criteria_reader(text: str, expected: tuple[object, ...]) -> None:
    assert read(text) == expected
