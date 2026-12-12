"""Facts for the cases of a criterion's test that the base broke
(`docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 1): a plan of three
criteria with one test each, a task on the standard track whose polish pass started at
`REFERENCE`, the tests of a red run at the tip and of its run again at the reference, and the
entry Lem keeps of a test it named as broken by the base."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.model.criteria.read import sheet_of
from lem.model.landing import checks_red
from lem.records.criteria import Criteria
from lem.records.landing.record import Landing
from lem.records.landing.start import BaseBroken, Polished
from lem.records.red import Inputs, Red, RedTest
from lem.records.task import Shape
from lem.records.work import Plan
from unit.landing.worlds import BASE, TIP

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.records.record import Record

# The pass's start: the commit a red test runs at again at `--done`.
REFERENCE = "8" * 40
PLAN = "docs/plans/2026-12-11-seats.md"
SEATS = "sh tests/seats.sh"
SEAT_FILES = ("tests/seats.sh", "tests/seat_rows.sh")
WORDS = "sh tests/words.sh"
WORD_FILES = ("tests/words.sh",)
LINES = "sh tests/lines.sh"
LINE_FILES = ("tests/lines.sh",)
# The test line of criterion 1, the one Lem names in the cases of the freeze.
SEAT_LINE = "   - test: `sh tests/seats.sh` in `tests/seats.sh`, `tests/seat_rows.sh`"
WORD_LINE = "   - test: `sh tests/words.sh` in `tests/words.sh`"
START = f"""# Seats by default

## Acceptance criteria

Size: full, because two readers of the seats.

1. A new task gets the default seats.
   1. The project names no seat.
   2. The task's record holds the default seats.
{SEAT_LINE}
2. The seats' words hold.
{WORD_LINE}
3. The lines of a seat hold.
   - test: `sh tests/lines.sh` in `tests/lines.sh`

## Tasks

1. The seats by default.
"""
# A file a repair moves a part of a test into, which no test line names at the pass's start.
MOVED = "tests/conftest.sh"


def files_of(command: str) -> tuple[str, ...]:
    """The files of a test's line in `START`."""
    named = {SEATS: SEAT_FILES, WORDS: WORD_FILES, LINES: LINE_FILES}
    return named[command]


def tip_test(criterion: int, command: str, *, branch: int, base: int = 1) -> RedTest:
    """A test of the run at the tip, with its exits on the branch and on the base and the
    problem the check gives them."""
    return RedTest(
        criterion=criterion,
        command=command,
        files=files_of(command),
        on_branch=branch,
        on_base=base,
        problem=checks_red.problem_of(branch, base),
    )


def again(criterion: int, command: str, exit_code: int) -> RedTest:
    """The same test run again on the branch at `REFERENCE`, with its exit there."""
    return RedTest(
        criterion=criterion,
        command=command,
        files=files_of(command),
        on_branch=exit_code,
    )


def run(*tests: RedTest) -> Red:
    """A run at `TIP` against `BASE` that did not hold."""
    return Red(
        ok=False,
        at=MOMENT,
        digest="d",
        inputs=Inputs(tip=TIP, base=BASE),
        tests=tests,
    )


def entry(criterion: int, command: str) -> BaseBroken:
    """The entry of a test Lem named as broken by the base: red at `TIP` of a run against
    `BASE`, and red at `REFERENCE` too."""
    return BaseBroken(
        criterion=criterion,
        command=command,
        files=files_of(command),
        base=BASE,
        reference=REFERENCE,
        tip=TIP,
        at=MOMENT,
    )


def said(refusal: Refusal | None) -> tuple[str, str, str] | None:
    """A refusal as its code, why and fix, which two refusals compare by."""
    if refusal is None:
        return None
    return (refusal.code, refusal.why, refusal.fix)


def polishing(*named: BaseBroken) -> Record:
    """A task of the standard track with `START` as its plan and its criteria, whose polish
    pass started at `REFERENCE` and is not done, with `named` on the landing's record."""
    sheet = sheet_of(START, PLAN)
    criteria = Criteria(size=sheet.size, why=sheet.why, criteria=sheet.criteria)
    made = record(
        status="landing",
        shape=Shape(type="fix", why="a fixture", track="full"),
        plan=Plan(path=PLAN),
        criteria=criteria,
    )
    landing = Landing(
        polished=Polished(before=REFERENCE, at=MOMENT),
        base_broken=named,
    )
    return replace(made, landing=landing)
