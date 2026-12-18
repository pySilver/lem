"""The pull request of a task whose criterion's test the base broke lists each repaired test
(criterion 8 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`, task 3, and
questions 1, 7 and 8 of its talk): the body holds a few lines for each, the criterion, its
command, the base commit and each file with the lines its diff adds and removes, as one of the
body's parts; the details hold the diff of its files from the base in a fold; a task with no named
test has no such part; and a named test whose command left its criterion's test lines makes the
request not green, save one the newest review named out of reach, which the landing deletes (the
owner's ruling "A test only for a break worth catching")."""

import re
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.app.landing import pr_repaired, pr_text
from lem.model.landing import green, repaired
from lem.model.landing.propose_facts import Facts
from lem.records.criterion import CriterionTest
from lem.records.landing.review import OutOfReach
from lem.records.landing.start import BaseBroken
from unit.landing.broke import REFERENCE
from unit.landing.proposals import FULL_NOTES, TESTED, full, with_landing
from unit.landing.test_short_body import body_of, details_of, fold_of, proposal_of
from unit.landing.worlds import BASE, MOMENT, TIP

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.record import Record

SHORT = 9
MOVED = "tests/part.sh"
# The repair's diff from the base: the test's fixture moved into a new file on its line.
ADDED_LINES = ('+cd "$(dirname "$0")/.."', "+grep -q y file.txt")
REMOVED_LINE = "-test -f fixture && grep -q y file.txt"
PATCH = "\n".join(
    (
        f"diff --git a/{MOVED} b/{MOVED}",
        "new file mode 100644",
        "index 0000000..1111111",
        "--- /dev/null",
        f"+++ b/{MOVED}",
        "@@ -0,0 +1,2 @@",
        *ADDED_LINES,
        "diff --git a/tests/t.sh b/tests/t.sh",
        "index 2222222..3333333 100644",
        "--- a/tests/t.sh",
        "+++ b/tests/t.sh",
        "@@ -1 +1 @@",
        REMOVED_LINE,
        "+sh tests/part.sh",
        "",
    )
)
OPENING = f"<details><summary>{pr_repaired.PART}</summary>"


def named(command: str) -> Record:
    """A task on the standard track whose landing named its criterion 1's test `command` as
    broken by the base `BASE`."""
    test = BaseBroken(
        criterion=1,
        command=command,
        files=("tests/t.sh",),
        base=BASE,
        reference=REFERENCE,
        tip=TIP,
        at=MOMENT,
    )
    return with_landing(full(), base_broken=(test,))


def repaired_record() -> Record:
    """Criterion 1's test named, and repaired by a fixture moved into `MOVED`, which the repair
    added to its line."""
    record = named(TESTED.tests[0].command)
    line = CriterionTest(command=TESTED.tests[0].command, files=("tests/t.sh", MOVED))
    criteria = record.task.criteria
    grown = (replace(TESTED, tests=(line,)), *criteria.criteria[1:])
    task = replace(record.task, criteria=replace(criteria, criteria=grown))
    return replace(record, task=task)


def counts_of(lines: list[str], path: str) -> list[str]:
    """The numbers on the one line of the body that names `path`, after it."""
    (line,) = (one for one in lines if f"`{path}`" in one)
    return re.findall(r"\d+", line.split(f"`{path}`", 1)[1])


def test_the_body_lists_a_repaired_test_and_the_details_hold_its_diff() -> None:
    record = repaired_record()
    facts = Facts(
        notes=FULL_NOTES, repaired=repaired.split(PATCH, ("tests/t.sh", MOVED))
    )
    body = body_of(record, facts)
    lines = body.splitlines()
    command = TESTED.tests[0].command
    (head,) = (one for one in lines if f"`{command}`" in one)
    assert "criterion 1" in head
    assert TESTED.text in head
    assert BASE[:SHORT] in head
    assert counts_of(lines, "tests/t.sh") == ["1", "1"]
    assert counts_of(lines, MOVED) == ["2", "0"]
    assert REMOVED_LINE not in body
    assert ADDED_LINES[1] not in body
    proposal = proposal_of(record, facts)
    assert pr_repaired.PART in dict(pr_text.parts(record, proposal, facts))
    folded = fold_of(details_of(record, facts).splitlines(), OPENING)
    assert {REMOVED_LINE, *ADDED_LINES} <= set(folded)


def test_a_task_with_no_named_test_has_no_such_part() -> None:
    record = full()
    facts = Facts(notes=FULL_NOTES)
    assert pr_repaired.PART not in body_of(record, facts)
    assert OPENING not in details_of(record, facts)
    proposal = proposal_of(record, facts)
    assert pr_repaired.PART not in dict(pr_text.parts(record, proposal, facts))


def still_on_its_line() -> Record:
    """Criterion 1's test named with the command its line still holds."""
    return named(TESTED.tests[0].command)


def left_its_line() -> Record:
    """Criterion 1's test named with a command its line no longer holds."""
    return named("sh tests/old.sh")


def named_out_of_reach() -> Record:
    """The test that left its line, which the newest review named out of reach."""
    record = left_its_line()
    landing = record.landing
    assert landing is not None
    reach = OutOfReach(criterion=1, path="tests/t.sh", test="test_t")
    last = replace(landing.reviews[-1], out_of_reach=(reach,))
    reviews = (*landing.reviews[:-1], last)
    return replace(record, landing=replace(landing, reviews=reviews))


@pytest.mark.parametrize(
    ("made", "dropped"),
    [
        pytest.param(still_on_its_line, False, id="its-command-still-on-its-line"),
        pytest.param(left_its_line, True, id="its-command-left-its-line"),
        pytest.param(
            named_out_of_reach,
            False,
            id="the-review-named-it-out-of-reach-once-deleted",
        ),
    ],
)
def test_a_named_test_whose_command_left_its_line_is_not_green_unless_out_of_reach(
    made: Callable[[], Record], *, dropped: bool
) -> None:
    found = green.found(made(), ())
    if not dropped:
        assert found == ()
        return
    (reason,) = found
    assert (reason.key.kind, reason.key.subject) == ("dropped", "1")
    assert reason.text is not None
    assert "criterion 1" in reason.text
    assert "sh tests/old.sh" in reason.text
