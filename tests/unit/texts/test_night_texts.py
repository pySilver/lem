"""The night's stage (`stages/night.md`), its row in `SKILL.md` and its page of the docs against
the owner's words of 2026-12-07: a night takes one item, or N with `/lem night N`, and opens
nothing while a task builds with no hold, which its report names ("one a time", "no point to
start a new task then"). The keys the stage reads of `lem task list` are those its rows print.

A real scheduled night is what tests how an agent follows the text.
"""

from pathlib import Path
from typing import get_args

import msgspec

from lem.app.tasks.listing import Row
from lem.records.task import Status

ROOT = Path(__file__).resolve().parents[3]
NIGHT = "skills/lem/stages/night.md"


def text(name: str) -> str:
    """A text of the repository, as one line with its bold marks gone, so that a sentence wrapped
    over two lines is found."""
    found = (ROOT / name).read_text(encoding="utf-8")
    return " ".join(found.replace("**", "").split())


def step(number: int) -> str:
    """One numbered step of the night's stage, up to the next one."""
    night = text(NIGHT)
    start = night.index(f" {number}. ")
    end = night.find(f" {number + 1}. ", start)
    return night[start:] if end < 0 else night[start:end]


def test_a_night_takes_one_item_or_the_n_of_its_line() -> None:
    candidates = step(2)
    assert (
        "Take the first one, or N when the job's line is `/lem night N`" in candidates
    )
    assert '"one a time" (the owner, 2026-12-07)' in candidates
    night = text(NIGHT)
    assert "Take the first four of them" not in night
    assert "Four is how many pull requests" not in night


def test_a_night_opens_nothing_while_a_task_builds_with_no_hold() -> None:
    brake = step(1)
    waits = brake.partition("Then read `lem task list`:")[2]
    assert waits.startswith(
        " with a task there `building` with no `hold`, open nothing"
    )
    assert "write the night report with its name" in waits
    assert '"no point to start a new task then", the owner, 2026-12-07' in waits
    assert "Any other task, held or not `building`, does not stop it." in waits


def test_a_night_reads_the_list_again_before_each_next_item() -> None:
    again = step(4).partition("Before each next item, read `lem task list` again:")[2]
    assert again.startswith(" with a task `building` with no `hold`, open nothing more")
    assert "end with the report" in again


def test_the_night_report_names_the_task_it_waited_for() -> None:
    report = step(5)
    assert (
        "the brake, or the task `building` the night waited for, when one stopped it;"
        in report
    )


def test_the_list_prints_what_the_night_reads() -> None:
    printed = tuple(field.encode_name for field in msgspec.structs.fields(Row))
    assert "status" in printed
    assert "hold" in printed
    assert "building" in get_args(Status.__value__)


def test_the_skill_row_of_the_night_gives_the_same_default() -> None:
    rows = text("skills/lem/SKILL.md").split(" | `night` | ")[1:]
    assert len(rows) == 1
    row = rows[0].partition(" | ")[0]
    assert "four at most" not in row
    assert (
        "opens the smallest backlog item, or N one after another (`/lem night N`)"
        in row
    )
    assert "opens nothing while another task builds" in row


def test_the_docs_say_one_item_and_the_wait() -> None:
    page = text("docs/night.md")
    assert "`/lem night` takes one item of `docs/backlog/`, the smallest." in page
    assert "`/lem night N` takes N items" in page
    assert (
        "A night also opens nothing while another task builds, and its report names that task."
        in page
    )
    assert "up to four items" not in page
