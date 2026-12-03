"""What the review is told of the proof on record (`app/landing/review_proof.py`): the files of
the overlay that the branch changed, from git's diff of the run's own base and tip, over every
test line."""

from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from msgspec.structs import replace

from lem.app.landing import review_proof
from lem.ports.git_facts import DiffStat
from lem.records.red import Inputs, Red, RedTest
from unit.landing.worlds import BASE, MOMENT, TIP

if TYPE_CHECKING:
    from lem.app.landing.frame import Context


class Diffs:
    """A git that knows one diff: the run's base to its tip."""

    def __init__(self, paths: tuple[str, ...]) -> None:
        self.paths = paths

    def diff_stat(self, where: Path, since: str, until: str) -> DiffStat:
        assert (where, since, until) == (Path("/w"), BASE, TIP)
        return DiffStat(paths=self.paths, added=1, removed=0)


def test_the_overlay_s_changed_files_are_named_over_every_test_line() -> None:
    # two criteria; criterion 2's line names a helper the branch changed, which lay over the
    # base for criterion 1's run too; tests/data.txt is named and unchanged
    first = RedTest(criterion=1, command="sh tests/a.sh", files=("tests/a.sh",))
    second = RedTest(
        criterion=2,
        command="sh tests/b.sh",
        files=("tests/b.sh", "./tests/helpers.sh", "tests/data.txt"),
    )
    red = Red(
        ok=True,
        at=MOMENT,
        digest="d",
        inputs=Inputs(tip=TIP, base=BASE),
        tests=(first, second),
    )
    changed = ("src/app.py", "tests/a.sh", "tests/b.sh", "tests/helpers.sh")
    context = cast(
        "Context",
        SimpleNamespace(ports=SimpleNamespace(git=Diffs(changed)), worktree=Path("/w")),
    )
    assert review_proof.overlaid(context, red) == (
        "./tests/helpers.sh",
        "tests/a.sh",
        "tests/b.sh",
    )


def test_the_same_line_two_times_under_one_criterion_is_one_entry_of_the_brief() -> (
    None
):
    once = RedTest(
        criterion=1, command="sh tests/a.sh", files=("tests/a.sh",), on_base=1
    )
    red = Red(
        ok=True,
        at=MOMENT,
        digest="d",
        inputs=Inputs(tip=TIP, base=BASE),
        tests=(
            once,
            replace(once, base_output="red/criterion-1.2-base.log"),
            replace(once, criterion=2),
        ),
    )
    criteria = SimpleNamespace(red=red)
    context = cast(
        "Context",
        SimpleNamespace(
            record=SimpleNamespace(task=SimpleNamespace(criteria=criteria)),
            folder=Path("/f"),
            ports=SimpleNamespace(git=Diffs(("tests/a.sh",))),
            worktree=Path("/w"),
        ),
    )
    told = review_proof.proven(context)
    assert [(one.criterion, one.printed) for one in told.tests] == [
        (1, "/f/red/criterion-1.2-base.log"),
        (2, None),
    ]
    assert told.overlaid == ("tests/a.sh",)
